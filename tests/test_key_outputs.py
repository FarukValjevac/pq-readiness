"""The key inventory in every output: CLI, Markdown, CBOM, SARIF, baseline and plan."""

import json
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import jsonschema
import pytest
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec, rsa
from cryptography.x509.oid import NameOID
from cyclonedx.schema import SchemaVersion
from cyclonedx.validation.json import JsonStrictValidator

from pq_readiness import plan
from pq_readiness.cbom import build_cbom
from pq_readiness.cli import main
from pq_readiness.deadlines import upcoming_for_key
from pq_readiness.keys import find_keys
from pq_readiness.report import render_repo_markdown
from pq_readiness.sarif import build_sarif

HERE = Path(__file__).parent
P256 = ec.generate_private_key(ec.SECP256R1())
RSA_2048 = rsa.generate_private_key(public_exponent=65537, key_size=2048)


def write_keys(folder: Path) -> None:
    folder.mkdir(exist_ok=True)
    (folder / "server.key").write_bytes(
        P256.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption())
    )
    name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "app.example")])
    now = datetime.now(UTC)
    cert = (
        x509.CertificateBuilder()
        .subject_name(name)
        .issuer_name(name)
        .public_key(RSA_2048.public_key())
        .serial_number(1)
        .not_valid_before(now - timedelta(days=1))
        .not_valid_after(datetime(2027, 3, 1, tzinfo=UTC))
        .sign(RSA_2048, hashes.SHA256())
    )
    (folder / "app.crt").write_bytes(cert.public_bytes(serialization.Encoding.PEM))


def test_deadlines_apply_to_keys_but_not_ca_only_rules() -> None:
    ids = [d.id for d in upcoming_for_key("ECDSA", "P-256", date(2026, 12, 6))]
    assert ids == ["nist-ir-8547-deprecated", "nist-ir-8547-disallowed"]  # Chrome's rule is for CA keys only
    # The final IR 8547 deprecates every key size, not only 112-bit keys as the draft did
    assert [d.id for d in upcoming_for_key("ECDSA", "P-384", date(2026, 12, 6))] == ids


def test_cbom_and_sarif_validate_with_keys(tmp_path: Path) -> None:
    write_keys(tmp_path)
    keys = find_keys(tmp_path)
    bom = build_cbom(keys=keys)
    assert JsonStrictValidator(SchemaVersion.V1_6).validate_str(json.dumps(bom)) is None
    types = {c["cryptoProperties"]["assetType"] for c in bom["components"]}
    assert types == {"certificate", "related-crypto-material"}
    sarif = build_sarif([], [], keys)
    jsonschema.validate(sarif, json.loads((HERE / "schemas" / "sarif-schema-2.1.0.json").read_text()))
    [result] = sarif["runs"][0]["results"]
    assert result["ruleId"] == "private-key-in-repository" and result["level"] == "error"
    assert "server.key" in json.dumps(result) and "app.crt" not in json.dumps(result)


def test_markdown_lists_keys_with_deadlines(tmp_path: Path) -> None:
    write_keys(tmp_path)
    md = render_repo_markdown("app", [], [], datetime(2026, 12, 6, tzinfo=UTC), keys=find_keys(tmp_path))
    assert "| Keys and certificates in the repository | 2 (1 private) |" in md
    assert "| `app.crt` (app.example) | certificate | RSA 2048 bits | 2027-03-01 | 2031-01-01, 2036-01-01 |" in md
    assert "| `server.key` | **private key: remove and rotate** | ECDSA P-256 |" in md
    assert "Nothing needs action" not in md


def test_cli_fails_on_a_leak_and_the_baseline_accepts_it(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    app = tmp_path / "app"
    write_keys(app)
    assert main(["repo", str(app)]) == 1
    out = capsys.readouterr().out
    assert (
        "server.key private key ECDSA P-256 LEAK" in " ".join(out.split())
        and "2 key(s) and certificate(s) stored (1 private)" in out
    )
    base = tmp_path / "b.json"
    assert main(["repo", str(app), "--write-baseline", str(base)]) == 0
    assert main(["repo", str(app), "--baseline", str(base)]) == 0
    (app / "new.key").write_bytes((app / "server.key").read_bytes())
    assert main(["repo", str(app), "--baseline", str(base)]) == 1
    assert "NEW  new.key  private key  ECDSA P-256" in capsys.readouterr().out


def test_certificates_alone_do_not_fail_the_check(tmp_path: Path) -> None:
    write_keys(tmp_path / "app")
    (tmp_path / "app" / "server.key").unlink()
    assert main(["repo", str(tmp_path / "app")]) == 0


def test_plan_inventory_includes_leaks(tmp_path: Path) -> None:
    write_keys(tmp_path)
    [item] = plan.inventory([], [], find_keys(tmp_path))
    assert item["severity"] == "high" and item["where"] == "server.key" and "rotate" in item["fix"]
