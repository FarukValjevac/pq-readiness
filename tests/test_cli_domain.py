from pathlib import Path

import pytest

from pq_readiness import cli, report
from pq_readiness.tls import ProbeError, ProbeResult


def fake_probe(target: str, timeout: float = 10.0) -> ProbeResult:
    if target == "down.example":
        raise ProbeError("down.example could not be resolved")
    group = "X25519MLKEM768" if target == "pq.example" else "x25519"
    return ProbeResult(target, 443, "TLSv1.3", group, "TLS_AES_256_GCM_SHA384", True, "python")


@pytest.fixture(autouse=True)
def no_network(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(cli, "probe", fake_probe)
    monkeypatch.setattr(report, "analyse_chain", lambda chain: [])


def test_ready_domain_exits_zero(capsys: pytest.CaptureFixture[str]) -> None:
    assert cli.main(["domain", "pq.example"]) == 0
    assert "pq.example:443  READY" in capsys.readouterr().out


def test_not_ready_domain_exits_one(capsys: pytest.CaptureFixture[str]) -> None:
    assert cli.main(["domain", "pq.example", "classic.example"]) == 1
    assert "classic.example:443  NOT READY" in capsys.readouterr().out


def test_unreachable_domain_exits_three(capsys: pytest.CaptureFixture[str]) -> None:
    assert cli.main(["domain", "classic.example", "down.example"]) == 3
    assert "down.example  ERROR" in capsys.readouterr().out


def test_markdown_file_is_written(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    target = tmp_path / "report.md"
    assert cli.main(["domain", "pq.example", "--markdown", str(target)]) == 0
    assert "| pq.example:443 | **ready** |" in target.read_text()
    assert f"Report written to {target}" in capsys.readouterr().out


def test_horizon_option_is_passed_on(monkeypatch: pytest.MonkeyPatch) -> None:
    from pq_readiness.report import Assessment, assess

    seen: list[int] = []

    def spy(result: ProbeResult, today: object = None, horizon: int = 365) -> Assessment:
        seen.append(horizon)
        return assess(result, horizon=horizon)

    monkeypatch.setattr(cli, "assess", spy)
    cli.main(["domain", "pq.example", "--horizon", "30"])
    assert seen == [30]
