from datetime import UTC, datetime

import pytest

from pq_readiness import report
from pq_readiness.certs import CertificateInfo
from pq_readiness.report import Verdict, assess, failed, render_terminal, worst
from pq_readiness.tls import ProbeResult

NOW = datetime(2026, 12, 5, tzinfo=UTC)
LEAF = CertificateInfo(
    "pq.example", "CA", "ECDSA", "P-256", "ecdsa-with-SHA256", datetime(2027, 3, 1, tzinfo=UTC), False
)


@pytest.fixture(autouse=True)
def fixed_chain(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(report, "analyse_chain", lambda chain: [LEAF])


def result(group: str, version: str = "TLSv1.3", verified: bool = True) -> ProbeResult:
    return ProbeResult("pq.example", 443, version, group, "TLS_AES_256_GCM_SHA384", verified, "python")


def test_hybrid_key_exchange_is_ready() -> None:
    a = assess(result("X25519MLKEM768"))
    assert a.verdict is Verdict.READY
    assert any("ECDSA P-256" in r for r in a.reasons)  # certificates noted, not counted


def test_classical_key_exchange_is_not_ready() -> None:
    a = assess(result("x25519"))
    assert a.verdict is Verdict.NOT_READY and "X25519MLKEM768" in a.reasons[0]


def test_kyber_draft_is_partly_ready() -> None:
    assert assess(result("X25519Kyber768Draft00")).verdict is Verdict.PARTLY_READY


def test_unverified_chain_downgrades_a_ready_domain() -> None:
    assert assess(result("X25519MLKEM768", verified=False)).verdict is Verdict.PARTLY_READY


def test_worst_verdict_wins() -> None:
    assert worst([assess(result("X25519MLKEM768")), failed("down.example", "unreachable")]) is Verdict.ERROR
    assert worst([]) is Verdict.READY


def test_terminal_output() -> None:
    out = render_terminal([assess(result("X25519MLKEM768")), failed("down.example", "could not be resolved")], NOW)
    assert "pq.example:443  READY" in out
    assert "TLS     TLSv1.3  X25519MLKEM768  (hybrid post-quantum)  via python" in out
    assert "cert   leaf   pq.example  ECDSA P-256" in out and "(86 days)" in out
    assert "down.example  ERROR\n  - could not be resolved" in out


def test_markdown_report() -> None:
    md = report.render_markdown(
        [assess(result("X25519MLKEM768")), failed("down.example", "could not be resolved")], NOW
    )
    assert "| pq.example:443 | **ready** | TLSv1.3 | X25519MLKEM768 (hybrid post-quantum) |" in md
    assert "| down.example | **error** |  |  |" in md
    assert "## down.example: error\n\n- could not be resolved" in md and "## Summary" in md
    assert "| pq.example | leaf | ECDSA P-256 | ecdsa-with-SHA256 | 2027-03-01 |" in md


def test_repo_markdown_has_the_same_layout() -> None:
    from pathlib import Path

    from pq_readiness.libraries import find_libraries
    from pq_readiness.rules import load_rules
    from pq_readiness.scanner import rank, scan

    fixtures = Path(__file__).parent / "fixtures"
    md = report.render_repo_markdown(
        "sample-app", rank(scan(fixtures / "sample-app", load_rules())), find_libraries(fixtures / "lockfiles"), NOW
    )
    assert md.startswith("# Post-quantum readiness report\n\nCodebase `sample-app`, checked 2026-12-05")
    assert "## Summary" in md and "| 1. Key exchange: recorded traffic can be decrypted later | 1 |" in md
    assert "- **RSA key generation or use** (RSA, high) at `auth.py:4`" in md and "  Fix: RSA is broken" in md
    assert "| jsonwebtoken | 9.0.2 | classical-only |" in md
