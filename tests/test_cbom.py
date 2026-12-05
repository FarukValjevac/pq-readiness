import json
from datetime import UTC, datetime
from pathlib import Path

import pytest
from cyclonedx.schema import SchemaVersion
from cyclonedx.validation.json import JsonStrictValidator

from pq_readiness import report
from pq_readiness.cbom import build_cbom
from pq_readiness.certs import CertificateInfo
from pq_readiness.libraries import find_libraries
from pq_readiness.rules import load_rules
from pq_readiness.scanner import scan
from pq_readiness.tls import ProbeResult

FIXTURES = Path(__file__).parent / "fixtures"


def test_cbom_validates_against_cyclonedx_1_6(monkeypatch: pytest.MonkeyPatch) -> None:
    cert = CertificateInfo(
        "pq.example", "CA", "ECDSA", "P-256", "ecdsa-with-SHA256", datetime(2027, 1, 1, tzinfo=UTC), False
    )
    monkeypatch.setattr(report, "analyse_chain", lambda chain: [cert])
    assessment = report.assess(ProbeResult("pq.example", 443, "TLSv1.3", "X25519MLKEM768", None, True, "python"))
    bom = build_cbom(scan(FIXTURES / "sample-app", load_rules()), find_libraries(FIXTURES / "lockfiles"), [assessment])
    error = JsonStrictValidator(SchemaVersion.V1_6).validate_str(json.dumps(bom))
    assert error is None, error
    names = {c["name"] for c in bom["components"]}
    assert {"RSA", "ECDH", "TLS", "jsonwebtoken", "TLS pq.example:443", "pq.example"} <= names
