import io
import json
import socket
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Never

import pytest

from pq_readiness import cli, joint, report, style, tls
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


@pytest.mark.parametrize("bad_host", ["a..example", "a" * 64 + ".example"])
def test_malformed_host_from_file_preserves_other_results(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch, bad_host: str
) -> None:
    def connect(address: tuple[str, int], timeout: float) -> Never:
        address[0].encode("idna")  # the same encoding failure as socket.create_connection, without DNS
        pytest.fail("unexpected network request")

    def probe(target: str) -> ProbeResult:
        return tls.probe(target) if target == bad_host else fake_probe(target)

    monkeypatch.setattr(socket, "create_connection", connect)
    monkeypatch.setattr(cli, "probe", probe)
    hosts = tmp_path / "hosts.txt"
    hosts.write_text(f"pq.example\n{bad_host}\nclassic.example\n")
    assert cli.main(["domain", "--hosts-file", str(hosts), "--out", str(tmp_path)]) == 3
    out = capsys.readouterr().out
    assert "pq.example:443  READY" in out
    assert f"{bad_host}  ERROR" in out
    assert "Not a valid host" in out
    assert "classic.example:443  NOT READY" in out
    report_text = (tmp_path / "domains-report.md").read_text()
    assert "| pq.example:443 | **ready** |" in report_text
    assert f"| {bad_host} | **error** |" in report_text
    assert "| classic.example:443 | **not ready** |" in report_text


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


def test_hosts_file_with_fifty_domains_gives_one_report_and_one_json(tmp_path: Path) -> None:
    hosts = tmp_path / "hosts.txt"
    names = [f"site{n}.example" for n in range(50)]
    hosts.write_text("# production\n\n" + "\n".join(names) + "\nsite0.example  # duplicate\npq.example\n")
    out = tmp_path / "out"
    assert cli.main(["domain", "pq.example", "--hosts-file", str(hosts), "--out", str(out), "--json"]) == 1
    report_md = (out / "domains-report.md").read_text()
    assert all(f"{name}:443" in report_md for name in names)
    items = json.loads((out / "domains.json").read_text())["items"]
    systems = list(dict.fromkeys(i["system"] for i in items))
    assert systems == ["pq.example:443"] + [f"{name}:443" for name in names]  # file order, duplicates once


def test_missing_hosts_file_or_no_hosts_is_a_usage_error(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert cli.main(["domain", "--hosts-file", str(tmp_path / "missing.txt")]) == 2
    assert "cannot read" in capsys.readouterr().err
    (tmp_path / "empty.txt").write_text("# nothing yet\n")
    assert cli.main(["domain", "--hosts-file", str(tmp_path / "empty.txt")]) == 2
    assert cli.main(["domain"]) == 2


class Terminal(io.StringIO):
    def isatty(self) -> bool:
        return True


@pytest.mark.parametrize("opt_out", ["--no-color", "NO_COLOR"])
def test_domain_cli_keeps_plain_output_files_and_exit_status(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, opt_out: str
) -> None:
    monkeypatch.delenv("NO_COLOR", raising=False)
    monkeypatch.setattr(style, "_windows_ready", True)
    monkeypatch.setattr(style, "plain", False)
    original_document = joint.document
    monkeypatch.setattr(joint, "document", lambda items: original_document(items, datetime(2026, 12, 5, tzinfo=UTC)))
    args = ["domain", "pq.example", "classic.example", "down.example", "--json", "--out", str(tmp_path)]
    plain = io.StringIO()
    stderr = io.StringIO()
    monkeypatch.setattr(sys, "stdout", plain)
    monkeypatch.setattr(sys, "stderr", stderr)
    assert cli.main(args) == 3
    expected = plain.getvalue()
    errors = stderr.getvalue()
    json_bytes = (tmp_path / "domains.json").read_bytes()
    assert "\033[" not in expected and "Summary" not in expected

    terminal = Terminal()
    monkeypatch.setattr(sys, "stdout", terminal)
    stderr.seek(0)
    stderr.truncate()
    assert cli.main(args) == 3
    assert "\033[32m✓ READY\033[0m" in terminal.getvalue()
    assert "\033[1;31m✗ NOT READY\033[0m" in terminal.getvalue()
    assert "\033[33m! ERROR\033[0m" in terminal.getvalue()
    assert (tmp_path / "domains.json").read_bytes() == json_bytes
    assert stderr.getvalue() == errors
    terminal.seek(0)
    terminal.truncate()
    stderr.seek(0)
    stderr.truncate()
    if opt_out == "NO_COLOR":
        monkeypatch.setenv("NO_COLOR", "1")
    else:
        args.append(opt_out)
    assert cli.main(args) == 3
    output = terminal.getvalue()
    before, divider, after = output.partition("\n" + "─" * 40 + "\nSummary\n")
    assert divider and "\033[" not in output
    assert before + "".join(after.splitlines(keepends=True)[5:]) == expected
    assert (tmp_path / "domains.json").read_bytes() == json_bytes
    assert stderr.getvalue() == errors
