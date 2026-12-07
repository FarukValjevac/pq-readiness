import json
from datetime import UTC, date, datetime
from pathlib import Path

from pq_readiness import joint
from pq_readiness.cli import main
from pq_readiness.keys import KeyItem
from pq_readiness.libraries import find_libraries
from pq_readiness.rules import load_rules
from pq_readiness.runtimes import find_runtimes
from pq_readiness.scanner import rank, scan

FIXTURES = Path(__file__).parent / "fixtures"
TODAY = date(2026, 12, 7)
FIELDS = [
    "system",
    "check",
    "verdict",
    "severity",
    "algorithm",
    "component",
    "location",
    "deadline_ids",
    "fix",
    "status",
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
