from datetime import UTC, datetime

import pytest

from pq_readiness import cli
from pq_readiness.certs import CertificateInfo
from pq_readiness.tls import ProbeError, ProbeResult


def fake_probe(target: str, timeout: float = 10.0) -> ProbeResult:
    if target == "down.example":
        raise ProbeError("down.example could not be resolved")
    group = "X25519MLKEM768" if target == "pq.example" else "x25519"
    return ProbeResult(target, 443, "TLSv1.3", group, "TLS_AES_256_GCM_SHA384", True, "python")


@pytest.fixture(autouse=True)
def no_network(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(cli, "probe", fake_probe)


def test_post_quantum_host_exits_zero(capsys: pytest.CaptureFixture[str]) -> None:
    assert cli.main(["domain", "pq.example"]) == 0
    assert "X25519MLKEM768  (hybrid post-quantum)" in capsys.readouterr().out


def test_classical_or_failing_host_exits_one(capsys: pytest.CaptureFixture[str]) -> None:
    assert cli.main(["domain", "pq.example", "classic.example", "down.example"]) == 1
    out = capsys.readouterr().out
    assert "x25519  (classical)" in out and "down.example: error: down.example could not be resolved" in out


def test_certificates_are_listed(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    leaf = CertificateInfo(
        "pq.example", "Example CA", "ECDSA", "P-256", "ecdsa-with-SHA256", datetime(2030, 1, 1, tzinfo=UTC), False
    )
    root = CertificateInfo(
        "Example CA",
        "Example CA",
        "RSA",
        "4096 bits",
        "sha384WithRSAEncryption",
        datetime(2035, 1, 1, tzinfo=UTC),
        True,
    )
    monkeypatch.setattr(cli, "analyse_chain", lambda chain: [leaf, root])
    cli.main(["domain", "pq.example"])
    out = capsys.readouterr().out
    assert "leaf   pq.example  ECDSA P-256  ecdsa-with-SHA256  expires 2030-01-01" in out
    assert "CA     Example CA  RSA 4096 bits" in out and "quantum-vulnerable" in out
