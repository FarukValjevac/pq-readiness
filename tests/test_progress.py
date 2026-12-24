import io
import re
import sys
import warnings
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Event
from typing import Never

import pytest

from pq_readiness import cli, plan, scanner, style
from pq_readiness.progress import INTERVAL, show_progress
from pq_readiness.rules import load_rules
from pq_readiness.tls import ProbeError


class Terminal(io.StringIO):
    def isatty(self) -> bool:
        return True

    def screen(self) -> str:
        """What a reader sees: `\\r` goes back to the start of the line and later characters replace earlier ones."""
        rows: list[list[str]] = [[]]
        column = 0
        for char in re.sub(r"\033\[[0-9;]*m", "", self.getvalue()):
            if char == "\n":
                rows.append([])
                column = 0
            elif char == "\r":
                column = 0
            else:
                rows[-1][column : column + 1] = [char]
                column += 1
        return "\n".join("".join(row).rstrip() for row in rows)


class Watched(Terminal):
    """A terminal that says when a text has been written to it."""

    def __init__(self, text: str) -> None:
        super().__init__()
        self.text = text
        self.shown = Event()

    def write(self, text: str) -> int:
        written = super().write(text)
        if self.text in text:
            self.shown.set()
        return written


@pytest.fixture(autouse=True)
def styling_allowed(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("NO_COLOR", raising=False)
    monkeypatch.setattr(style, "plain", False)
    monkeypatch.setattr(style, "_windows_ready", True)


def one_terminal(monkeypatch: pytest.MonkeyPatch) -> Terminal:
    """Show stdout and stderr in the same terminal, as in an interactive shell."""
    both = Terminal()
    monkeypatch.setattr(sys, "stdout", both)
    monkeypatch.setattr(sys, "stderr", both)
    return both


def fail_probe(host: str) -> Never:
    raise ProbeError(f"{host} is down")


@pytest.fixture(params=["repo", "domain"])
def command(request: pytest.FixtureRequest, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """A command that has three things to work through, without network."""
    monkeypatch.setattr(cli, "probe", fail_probe)
    if request.param == "domain":
        return ["domain", "a.example", "b.example", "c.example"]
    app = tmp_path / "app"
    app.mkdir()
    for name in ("a.py", "b.py", "c.py"):
        (app / name).write_text("print('hello')\n")
    return ["repo", str(app)]


FIRST_LINE = {"repo": "scanning 0/3 files", "domain": "checking 0/3 domains"}


def test_shows_progress_on_a_terminal(command: list[str], monkeypatch: pytest.MonkeyPatch) -> None:
    stderr = Terminal()
    monkeypatch.setattr(sys, "stderr", stderr)
    cli.main(command)
    assert stderr.getvalue().startswith("\r" + FIRST_LINE[command[0]])
    assert "\n" not in stderr.getvalue() and "\033" not in stderr.getvalue()
    assert stderr.screen() == ""


@pytest.mark.parametrize("reason", ["not a terminal", "NO_COLOR", "--no-color"])
def test_stderr_stays_empty_without_a_styled_terminal(
    command: list[str], monkeypatch: pytest.MonkeyPatch, reason: str
) -> None:
    stderr = io.StringIO() if reason == "not a terminal" else Terminal()
    monkeypatch.setattr(sys, "stderr", stderr)
    monkeypatch.setattr(sys, "stdout", Terminal())
    if reason == "NO_COLOR":
        monkeypatch.setenv("NO_COLOR", "1")
    cli.main([*command, "--no-color"] if reason == "--no-color" else command)
    assert stderr.getvalue() == ""


def test_works_with_a_closed_stderr(command: list[str], monkeypatch: pytest.MonkeyPatch) -> None:
    stdout = Terminal()
    monkeypatch.setattr(sys, "stdout", stdout)
    monkeypatch.setattr(sys, "stderr", None)  # Python's value for `2>&-`
    cli.main(command)
    assert "Report written to" in stdout.getvalue()


def test_a_single_domain_shows_no_progress(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(cli, "probe", fail_probe)
    stderr = Terminal()
    monkeypatch.setattr(sys, "stderr", stderr)
    cli.main(["domain", "a.example"])
    assert stderr.getvalue() == ""


def test_results_leave_no_trace_of_the_progress_line(command: list[str], monkeypatch: pytest.MonkeyPatch) -> None:
    terminal = one_terminal(monkeypatch)
    cli.main(command)
    assert FIRST_LINE[command[0]] in terminal.getvalue()
    without_progress = Terminal()
    monkeypatch.setattr(sys, "stdout", without_progress)
    monkeypatch.setattr(sys, "stderr", io.StringIO())
    cli.main(command)
    assert terminal.screen() == without_progress.screen()


@pytest.mark.parametrize("command", ["repo"], indirect=True)
def test_stderr_message_starts_on_a_clean_line(command: list[str], monkeypatch: pytest.MonkeyPatch) -> None:
    terminal = one_terminal(monkeypatch)

    def unreachable(*args: object) -> Never:
        raise OSError("connection refused")

    monkeypatch.setattr(plan, "generate", unreachable)
    cli.main([*command, "--plan"])
    assert "\nMigration plan failed: connection refused." in terminal.screen()
    assert "scanning" not in terminal.screen()


@pytest.mark.parametrize("error", [RuntimeError, KeyboardInterrupt])
def test_line_is_cleared_when_the_work_stops_early(
    command: list[str], monkeypatch: pytest.MonkeyPatch, error: type[BaseException]
) -> None:
    terminal = one_terminal(monkeypatch)

    def stop(*args: object, **kwargs: object) -> Never:
        raise error

    monkeypatch.setattr(cli, "probe", stop)
    monkeypatch.setattr(scanner, "Finding", stop)
    if command[0] == "repo":
        (Path(command[1]) / "b.py").write_text("needle\n")
        rules = Path("rules.yaml")
        rules.write_text("- {id: x, title: X, algorithm: X, category: key, severity: low, patterns: [needle], fix: x}")
        command = [*command, "--rules", str(rules)]
    with pytest.raises(error):
        cli.main(command)
    assert "0/3" in terminal.getvalue()
    assert terminal.screen() == ""


def show_on_stderr(
    message: Warning | str,
    category: type[Warning],
    filename: str,
    lineno: int,
    file: object = None,
    line: object = None,
) -> None:
    """What Python does with a warning; pytest replaces that with its own recording."""
    sys.stderr.write(f"{category.__name__}: {message}\n")


def test_warnings_from_the_checks_never_touch_the_progress_line(monkeypatch: pytest.MonkeyPatch) -> None:
    terminal = Watched("checking 0/3 domains")
    monkeypatch.setattr(sys, "stdout", terminal)
    monkeypatch.setattr(sys, "stderr", terminal)

    def warn(host: str) -> Never:
        assert terminal.shown.wait(timeout=2)
        warnings.warn(f"odd certificate at {host}", UserWarning, stacklevel=1)
        fail_probe(host)

    monkeypatch.setattr(cli, "probe", warn)
    monkeypatch.setattr(warnings, "showwarning", show_on_stderr)
    hosts = ["a.example", "b.example", "c.example"]
    cli.main(["domain", *hosts])
    assert "checking" not in terminal.screen()
    shown = [line for line in terminal.screen().splitlines() if "odd certificate" in line]
    assert sorted(shown) == [f"UserWarning: odd certificate at {host}" for host in hosts]
    assert warnings.showwarning is show_on_stderr


def test_warnings_are_shown_after_an_error_too(monkeypatch: pytest.MonkeyPatch) -> None:
    terminal = one_terminal(monkeypatch)
    monkeypatch.setattr(warnings, "showwarning", show_on_stderr)
    with pytest.raises(KeyboardInterrupt), show_progress("scanning {}/{} files") as progress:
        assert progress
        progress(0, 3)
        warnings.warn("odd file", UserWarning, stacklevel=1)
        raise KeyboardInterrupt
    assert terminal.screen() == "UserWarning: odd file\n"
    assert warnings.showwarning is show_on_stderr


def test_warnings_are_left_alone_without_progress(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(sys, "stderr", io.StringIO())
    monkeypatch.setattr(warnings, "showwarning", show_on_stderr)
    with show_progress("scanning {}/{} files"):
        assert warnings.showwarning is show_on_stderr


def test_the_count_is_current_while_a_slow_domain_is_checked(monkeypatch: pytest.MonkeyPatch) -> None:
    stderr = Watched("checking 2/3 domains")
    seen_in_time: list[bool] = []

    def probe(host: str) -> Never:
        if host == "slow.example":
            seen_in_time.append(stderr.shown.wait(timeout=INTERVAL * 8))
        fail_probe(host)

    monkeypatch.setattr(sys, "stderr", stderr)
    monkeypatch.setattr(cli, "probe", probe)
    cli.main(["domain", "slow.example", "a.example", "b.example"])
    assert seen_in_time == [True]


def test_an_interrupted_check_does_not_start_the_remaining_domains(monkeypatch: pytest.MonkeyPatch) -> None:
    started: list[str] = []
    stopping = Event()

    class Pool(ThreadPoolExecutor):
        def shutdown(self, wait: bool = True, *, cancel_futures: bool = False) -> None:
            super().shutdown(wait=False, cancel_futures=cancel_futures)
            stopping.set()
            super().shutdown(wait=wait)

    def probe(host: str) -> Never:
        started.append(host)
        if len(started) > 1:  # the first check finishes, the second is still running at the interrupt
            stopping.wait()
        raise ProbeError(f"{host} is down")

    def interrupt(done: int, total: int) -> None:
        if done:
            raise KeyboardInterrupt

    monkeypatch.setattr(cli, "ThreadPoolExecutor", Pool)
    monkeypatch.setattr(cli, "PARALLEL_PROBES", 1)
    monkeypatch.setattr(cli, "probe", probe)
    with pytest.raises(KeyboardInterrupt):
        cli.assess_domains([f"site{n}.example" for n in range(10)], progress=interrupt)
    assert len(started) <= 2


def test_updates_are_throttled(monkeypatch: pytest.MonkeyPatch) -> None:
    stderr = Terminal()
    monkeypatch.setattr(sys, "stderr", stderr)
    now = 100.0
    with show_progress("scanning {}/{} files", clock=lambda: now) as progress:
        assert progress
        for done in range(1000):  # ten seconds of work, 10 ms per file
            progress(done, 1000)
            now += 0.01
    lines = re.findall(r"scanning (\d+)/1000 files", stderr.getvalue())
    assert lines[0] == "0"
    assert 10 <= len(lines) <= 10 / INTERVAL + 1
    assert INTERVAL >= 0.2
    assert stderr.screen() == ""


def test_scan_reports_every_file_and_is_silent_on_its_own(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    for name in ("a.txt", "b.txt"):
        (tmp_path / name).write_text("hello\n")
    seen: list[tuple[int, int]] = []
    scanner.scan(tmp_path, [], progress=lambda done, total: seen.append((done, total)))
    assert seen == [(0, 2), (1, 2)]
    scanner.scan(tmp_path, [])
    assert capsys.readouterr() == ("", "")


def test_a_file_deleted_during_the_scan_is_skipped(tmp_path: Path) -> None:
    app = tmp_path / "app"
    app.mkdir()
    rules = tmp_path / "rules.yaml"
    rules.write_text("- {id: x, title: X, algorithm: X, category: key, severity: low, patterns: [needle], fix: x}")
    for name in ("a.txt", "b.txt", "c.txt"):
        (app / name).write_text("needle\n")

    def delete_b(done: int, total: int) -> None:
        (app / "b.txt").unlink(missing_ok=True)

    found = scanner.scan(app, load_rules([rules]), progress=delete_b)
    assert [f.path for f in found if f.rule.id == "x"] == ["a.txt", "c.txt"]


def test_domains_keep_their_order_and_are_all_counted(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(cli, "probe", fail_probe)
    hosts = [f"site{n}.example" for n in range(20)]
    seen: list[tuple[int, int]] = []
    results = cli.assess_domains(hosts, progress=lambda done, total: seen.append((done, total)))
    assert [r.target for r in results] == hosts
    assert seen[0] == (0, 20) and seen[-1] == (20, 20)
    assert seen == sorted(seen)
