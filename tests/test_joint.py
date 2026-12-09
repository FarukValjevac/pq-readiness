import json
from datetime import UTC, date, datetime
from pathlib import Path

import pytest

from pq_readiness import cli, joint, report
from pq_readiness.certs import CertificateInfo
from pq_readiness.cli import main
from pq_readiness.keys import KeyItem
from pq_readiness.libraries import Library, find_libraries
from pq_readiness.report import assess, failed
from pq_readiness.rules import load_rules
from pq_readiness.runtimes import find_runtimes
from pq_readiness.scanner import rank, scan
from pq_readiness.tls import ProbeResult

FIXTURES = Path(__file__).parent / "fixtures"
TODAY = date(2026, 12, 7)
FIELDS = [
    "system",
    "repository",
    "check",
    "verdict",
    "severity",
    "algorithm",
    "component",
    "location",
    "deadline_ids",
    "fix",
    "status",
    "purl",
    "runtime_id",
]


def test_document_has_the_shared_top_level() -> None:
    doc = joint.document([], datetime(2026, 12, 7, 13, 0, tzinfo=UTC))
    assert doc == {
        "schema_version": 1,
        "tool": "pq-readiness",
        "version": doc["version"],
        "generated": "2026-12-07T13:00:00Z",
        "items": [],
    }


def test_code_findings_need_action_and_carry_deadline_ids() -> None:
    findings = rank(scan(FIXTURES / "sample-app", load_rules([])))
    items = joint.repo_items("sample-app", findings, [], [], [], TODAY)
    assert items and all(list(i) == FIELDS for i in items)
    rsa = next(i for i in items if i["check"] == "rsa-keygen")
    assert rsa == {
        "repository": None,
        "system": "sample-app",
        "check": "rsa-keygen",
        "verdict": None,
        "severity": "high",
        "algorithm": "RSA",
        "component": None,
        "location": {"file": "auth.py", "line": 4},
        "deadline_ids": ["nist-ir-8547-deprecated", "nist-ir-8547-disallowed"],
        "fix": rsa["fix"],
        "status": "needs-action",
        "purl": None,
        "runtime_id": None,
    }
    assert rsa["fix"]


def test_libraries_and_runtimes_say_whether_they_need_action() -> None:
    root = FIXTURES / "lockfiles"
    items = joint.repo_items("lockfiles", [], find_libraries(root), [], find_runtimes(root), TODAY)
    checks = {i["check"] for i in items}
    assert checks == {"library", "runtime"}
    for i in items:
        assert i["status"] in ("needs-action", "ok") and i["location"]["line"] is None and i["component"]
        assert (i["status"] == "needs-action") == (i["fix"] is not None)
    assert any(i["status"] == "needs-action" for i in items) and any(i["status"] == "ok" for i in items)
    for i in items:
        assert (i["purl"] is not None) == (i["check"] == "library")
        assert (i["runtime_id"] is not None) == (i["check"] == "runtime")
    purls = {i["purl"] for i in items}
    assert {"pkg:composer/firebase/php-jwt@6.10.1", "pkg:gem/jwt@2.9.3"} <= purls
    assert {i["runtime_id"] for i in items} - {None} <= {"go", "nodejs", "java", "dotnet", "openssl"}


def test_purl_leaves_out_an_unknown_version() -> None:
    lib = Library("maven", "org.example:lib", "?", "pom.xml", "classical-only", "note")
    assert lib.purl == "pkg:maven/org.example/lib"
    assert Library("npm", "@noble/post-quantum", "0.5.0", "package-lock.json", "pq-library", "n").purl == (
        "pkg:npm/%40noble/post-quantum@0.5.0"
    )


def test_keys_get_deadlines_and_private_keys_need_action() -> None:
    cert = KeyItem("app.crt", "certificate", "RSA", "2048 bits", subject="app.example")
    leak = KeyItem("server.key", "private key", "ECDSA", "P-256")
    crt, key = joint.repo_items("app", [], [], [cert, leak], [], TODAY)
    assert (crt["status"], crt["severity"], crt["fix"], crt["algorithm"]) == ("ok", "low", None, "RSA 2048 bits")
    assert crt["deadline_ids"] == ["nist-ir-8547-deprecated", "nist-ir-8547-disallowed"]
    assert (key["status"], key["severity"], key["component"]) == ("needs-action", "high", "private key")
    assert key["fix"] and key["location"] == {"file": "server.key", "line": None}


def test_repo_json_option_writes_the_file(tmp_path: Path) -> None:
    out = tmp_path / "result.json"
    assert main(["repo", str(FIXTURES / "sample-app"), "--json", str(out)]) == 1
    doc = json.loads(out.read_text())
    assert doc["tool"] == "pq-readiness" and doc["items"]
    assert {i["system"] for i in doc["items"]} == {str(FIXTURES / "sample-app")}


LEAF = CertificateInfo("pq.example", "CA", "ECDSA", "P-256", "sha256", datetime(2027, 3, 1, tzinfo=UTC), False)
CA = CertificateInfo("WE1", "Root", "ECDSA", "P-256", "sha384", datetime(2029, 1, 1, tzinfo=UTC), True)


def domain(group: str, version: str = "TLSv1.3", chain: tuple[CertificateInfo, ...] = (LEAF,)) -> list[joint.Item]:
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(report, "analyse_chain", lambda _: list(chain))
        result = ProbeResult("pq.example", 443, version, group, "TLS_AES_256_GCM_SHA384", True, "python")
        return joint.domain_items([assess(result, today=TODAY)], TODAY)


def test_ready_domain_with_a_near_deadline_needs_action_on_the_chain() -> None:
    kex, chain = domain("X25519MLKEM768", chain=(LEAF, CA))
    assert all(list(i) == FIELDS for i in (kex, chain))
    assert (kex["verdict"], kex["status"], kex["severity"], kex["fix"]) == ("needs-action", "ok", "low", None)
    assert (kex["algorithm"], kex["component"], kex["location"]) == ("X25519MLKEM768", "TLSv1.3", None)
    assert (chain["check"], chain["status"], chain["algorithm"], chain["component"]) == (
        "certificate-chain",
        "needs-action",
        "ECDSA P-256",
        "WE1",
    )
    assert chain["deadline_ids"] == ["chrome-p256-ca", "nist-ir-8547-deprecated", "nist-ir-8547-disallowed"]
    assert chain["fix"] and "P-256" in chain["fix"]


def test_ready_domain_with_only_distant_deadlines_is_ok() -> None:
    kex, chain = domain("X25519MLKEM768")
    assert (kex["verdict"], chain["status"], chain["fix"]) == ("ready", "ok", None)
    assert chain["deadline_ids"] == ["nist-ir-8547-deprecated", "nist-ir-8547-disallowed"]


def test_classical_and_old_tls_domains_need_action_on_the_key_exchange() -> None:
    [kex, _] = domain("x25519")
    assert (kex["verdict"], kex["status"], kex["severity"]) == ("not-ready", "needs-action", "high")
    assert "X25519MLKEM768" in kex["fix"]
    [kex, _] = domain("X25519MLKEM768", version="TLSv1.2")
    assert (kex["verdict"], kex["status"], kex["severity"]) == ("partly-ready", "needs-action", "medium")


def test_unreachable_domain_is_one_error_item() -> None:
    [only] = joint.domain_items([failed("down.example:443", "could not be resolved")], TODAY)
    assert (only["check"], only["verdict"], only["status"], only["algorithm"]) == (
        "tls-key-exchange",
        "error",
        "needs-action",
        None,
    )
    assert "could not be resolved" in only["fix"]


def test_domain_json_option_writes_the_file(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        cli, "probe", lambda host, timeout=10.0: ProbeResult(host, 443, "TLSv1.3", "x25519", "c", True, "python")
    )
    monkeypatch.setattr(report, "analyse_chain", lambda _: [])
    out = tmp_path / "domains.json"
    assert cli.main(["domain", "a.example", "b.example", "--json", str(out)]) == 1
    items = json.loads(out.read_text())["items"]
    assert [i["system"] for i in items] == ["a.example:443"] * 2 + ["b.example:443"] * 2


@pytest.mark.parametrize(
    ("url", "name"),
    [
        ("https://github.com/Owner/Repo.git", "github.com/owner/repo"),
        ("https://user:secret@github.com:443/owner/repo/", "github.com/owner/repo"),
        ("git@github.com:owner/repo.git", "github.com/owner/repo"),
        ("ssh://git@gitlab.example.org:2222/group/sub/repo.git", "gitlab.example.org/group/sub/repo"),
        ("/srv/git/repo.git", None),
        ("file:///srv/git/repo.git", None),
    ],
)
def test_remote_is_normalised(url: str, name: str | None) -> None:
    assert joint.normalise_remote(url) == name


def git_repo(root: Path, config: str) -> Path:
    (root / ".git").mkdir(parents=True)
    (root / ".git" / "config").write_text(config)
    (root / "src").mkdir()
    return root / "src"


def test_repository_comes_from_origin_of_the_enclosing_git_root(tmp_path: Path) -> None:
    folder = git_repo(
        tmp_path / "app",
        '[core]\n\tbare = false\n[remote "upstream"]\n\turl = https://github.com/other/app\n'
        '[remote "origin"]\n\turl = git@github.com:Owner/App.git\n',
    )
    assert joint.repository_name(folder) == "github.com/owner/app"


def test_repository_is_null_without_origin(tmp_path: Path) -> None:
    folder = git_repo(tmp_path / "app", '[remote "upstream"]\n\turl = https://github.com/other/app\n')
    assert joint.repository_name(folder) is None


def test_repo_items_carry_the_repository_and_domains_do_not() -> None:
    items = joint.repo_items("app", [], [], [], [], TODAY, "github.com/owner/app")
    assert all(i["repository"] == "github.com/owner/app" for i in items)
    assert joint.item("a.example:443", "tls-key-exchange", severity="high", status="ok")["repository"] is None
