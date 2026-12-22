import io
import sys
from datetime import UTC, datetime

import pytest

from pq_readiness import report, style
from pq_readiness.certs import CertificateInfo
from pq_readiness.report import Assessment, Verdict, assess, failed, render_terminal, worst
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
    assert (
        "- **RSA key generation or use** (RSA, high, hard-coded) at `auth.py:4`" in md and "  Fix: RSA is broken" in md
    )
    assert "| jsonwebtoken | 9.0.2 | classical-only |" in md
    assert "Catalogue reviewed 2026-12-06; check the release notes" in md
    assert (
        "  Deadline: 2031-01-01 (final, verified on 2026-12-07), NIST deprecates" in md
        and "NIST deprecates quantum-vulnerable public-key algorithms." in md
    )
    assert (
        "  Deadline: 2036-01-01 (final, verified on 2026-12-07), NIST disallows" in md
        and "NIST disallows quantum-vulnerable public-key algorithms." in md
    )


def test_ready_today_with_a_near_deadline_needs_action(monkeypatch: pytest.MonkeyPatch) -> None:
    ca = CertificateInfo("WE1", "Root", "ECDSA", "P-256", "ecdsa-with-SHA384", datetime(2029, 1, 1, tzinfo=UTC), True)
    monkeypatch.setattr(report, "analyse_chain", lambda chain: [LEAF, ca])
    a = assess(result("X25519MLKEM768"), today=NOW.date())
    assert a.verdict is Verdict.ACTION_NEEDED and a.verdict_text == "ready, action needed by 2027-03-15"
    assert "Fine today, but must change by 2027-03-15" in a.reasons[-1]
    assert assess(result("X25519MLKEM768"), today=NOW.date(), horizon=30).verdict is Verdict.READY
    out = render_terminal([a], NOW)
    assert (
        "pq.example:443  READY, ACTION NEEDED BY 2027-03-15" in out
        and "upcoming 2027-03-15 (100 days, announced, verified on 2026-12-07)" in out
    )
    md = report.render_markdown([a], NOW)
    assert "**Upcoming deadlines:**" in md
    assert "- **2027-03-15** (announced, verified on 2026-12-07):" in md


class Terminal(io.StringIO):
    def isatty(self) -> bool:
        return True


@pytest.fixture
def colors_allowed(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(style, "plain", False)
    monkeypatch.delenv("NO_COLOR", raising=False)
    monkeypatch.setattr(style, "_windows_ready", True)


@pytest.mark.parametrize(
    ("verdict", "code", "marker"),
    [
        (Verdict.READY, "32", "✓"),
        (Verdict.ACTION_NEEDED, "33", "!"),
        (Verdict.PARTLY_READY, "33", "!"),
        (Verdict.NOT_READY, "1;31", "✗"),
        (Verdict.ERROR, "33", "!"),
    ],
)
def test_verdict_colors_and_symbols(
    colors_allowed: None, monkeypatch: pytest.MonkeyPatch, verdict: Verdict, code: str, marker: str
) -> None:
    monkeypatch.setattr(sys, "stdout", Terminal())
    output = render_terminal([Assessment("test.example", verdict, ["reason"])], NOW)
    assert output == f"\033[1mtest.example\033[0m  \033[{code}m{marker} {verdict.label.upper()}\033[0m\n  - reason\n"


def test_terminal_dims_dates_and_source(colors_allowed: None, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(sys, "stdout", Terminal())
    ca = CertificateInfo("WE1", "Root", "ECDSA", "P-256", "ecdsa-with-SHA384", datetime(2029, 1, 1, tzinfo=UTC), True)
    monkeypatch.setattr(report, "analyse_chain", lambda chain: [LEAF, ca])
    a = assess(result("X25519MLKEM768"), today=NOW.date())
    out = render_terminal([a], NOW)
    assert "\033[33m! READY, ACTION NEEDED BY 2027-03-15\033[0m" in out
    assert "\033[2m2027-03-15 (100 days, announced, verified on 2026-12-07)\033[0m" in out
    assert "\033[2mvia python\033[0m" in out
    assert "\033[2mexpires 2027-03-01 (86 days)\033[0m" in out


def test_terminal_summary_counts_all_verdicts(colors_allowed: None, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(sys, "stdout", Terminal())
    assessments = [Assessment("test.example", verdict, []) for verdict in Verdict]
    assessments.append(Assessment("second.example", Verdict.READY, []))
    output = render_terminal(assessments, NOW)
    summary = output.split("\n" + "─" * 40 + "\nSummary\n")[1]
    assert summary == (
        "\033[32m  ready:                 2\033[0m\n"
        "\033[33m  ready, action needed:  1\033[0m\n"
        "\033[33m  partly ready:          1\033[0m\n"
        "\033[1;31m  not ready:             1\033[0m\n"
        "\033[33m  error:                 1\033[0m\n"
    )


def test_plain_render_preserves_previous_output(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(sys, "stdout", io.StringIO())
    assessments = [Assessment("one.example", Verdict.READY, ["first"]), failed("down.example", "unreachable")]
    assert (
        render_terminal(assessments, NOW) == "one.example  READY\n  - first\n\ndown.example  ERROR\n  - unreachable\n"
    )
