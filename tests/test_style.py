import io
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import ANY, Mock

import pytest

from pq_readiness import style
from pq_readiness.cli import main


class Terminal(io.StringIO):
    def isatty(self) -> bool:
        return True


@pytest.fixture(autouse=True)
def colors_allowed(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("NO_COLOR", raising=False)
    monkeypatch.setattr(style, "plain", False)
    # The simulated terminal must not probe pytest's captured stdout.
    monkeypatch.setattr(style, "_windows_ready", True)


def test_styles_a_terminal() -> None:
    assert style.enabled(Terminal())
    assert style.color("high", "high", Terminal()) == "\033[1;31mhigh\033[0m"
    assert style.symbol("ok", Terminal()) == "✓ "


def test_stays_plain_without_a_terminal() -> None:
    assert not style.enabled(io.StringIO())
    assert style.color("high", "high", io.StringIO()) == "high"
    assert style.symbol("action", io.StringIO()) == ""


def test_stays_plain_without_windows_console(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(style, "_windows_terminal", lambda: False)
    assert not style.enabled(Terminal())
    assert style.color("high", "high", Terminal()) == "high"
    assert style.symbol("ok", Terminal()) == ""


@pytest.mark.parametrize(
    ("read_mode", "enable_mode", "expected"),
    [(False, True, False), (True, False, False), (True, True, True)],
)
def test_windows_console_setup(
    monkeypatch: pytest.MonkeyPatch, read_mode: bool, enable_mode: bool, expected: bool
) -> None:
    import ctypes

    kernel32 = Mock()
    kernel32.GetStdHandle.return_value = 123
    kernel32.GetConsoleMode.return_value = read_mode
    kernel32.SetConsoleMode.return_value = enable_mode
    monkeypatch.setattr(sys, "platform", "win32")
    monkeypatch.setattr(ctypes, "windll", SimpleNamespace(kernel32=kernel32), raising=False)
    monkeypatch.setattr(style, "_windows_ready", None)

    assert style._windows_terminal() is expected
    assert style._windows_terminal() is expected
    kernel32.GetStdHandle.assert_called_once_with(-11)
    kernel32.GetConsoleMode.assert_called_once_with(123, ANY)
    if read_mode:
        kernel32.SetConsoleMode.assert_called_once_with(123, 0x0004)
    else:
        kernel32.SetConsoleMode.assert_not_called()


def test_stays_plain_with_no_color(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("NO_COLOR", "1")
    assert not style.enabled(Terminal())


def test_an_empty_no_color_does_not_switch_it_off(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("NO_COLOR", "")
    assert style.enabled(Terminal())


def test_no_color_flag(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    (tmp_path / "app").mkdir()
    main(["repo", str(tmp_path / "app"), "--no-color"])
    assert not style.enabled(Terminal())
    main(["repo", str(tmp_path / "app")])
    assert style.enabled(Terminal())


def test_repo_output_is_plain_in_a_pipe(capsys: pytest.CaptureFixture[str]) -> None:
    app = Path(__file__).parent / "fixtures" / "sample-app"
    main(["repo", str(app)])
    output = capsys.readouterr().out
    assert "\033[" not in output
    assert "\nSummary\n" not in output


@pytest.mark.parametrize("color_off", [None, "--no-color", "NO_COLOR"])
def test_repo_terminal_summary(monkeypatch: pytest.MonkeyPatch, color_off: str | None) -> None:
    app = Path(__file__).parent / "fixtures" / "sample-app"
    terminal = Terminal()
    monkeypatch.setattr(sys, "stdout", terminal)
    args = ["repo", str(app)]
    if color_off == "--no-color":
        args.append(color_off)
    elif color_off == "NO_COLOR":
        monkeypatch.setenv(color_off, "1")

    assert main(args) == 1
    rule = "─" * 40
    rows = [
        "  Findings in code:      5 (2 high, 3 medium, 0 low)",
        "  Libraries need action: 0",
        "  Runtimes to upgrade:   0",
        "  Keys and certificates: 0 (0 private leaks)",
    ]
    if color_off is None:
        rows = [f"\033[1;31m{rows[0]}\033[0m", *(f"\033[32m{row}\033[0m" for row in rows[1:])]
    final = "5 finding(s) in code, 0 of 0 crypto librar(ies) need action"
    assert terminal.getvalue().splitlines()[-8:] == ["", rule, "Summary", *rows, final]


def test_repo_summary_shows_library_and_runtime_actions(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    fixtures = Path(__file__).parent / "fixtures" / "lockfiles"
    (tmp_path / "requirements.txt").write_text((fixtures / "requirements.txt").read_text())
    (tmp_path / ".nvmrc").write_text("v22.11.0\n")
    terminal = Terminal()
    monkeypatch.setattr(sys, "stdout", terminal)
    assert main(["repo", str(tmp_path)]) == 1
    summary = terminal.getvalue().split("\nSummary\n")[1]
    assert "\033[33m  Libraries need action: 1\033[0m" in summary
    assert "\033[33m  Runtimes to upgrade:   1\033[0m" in summary


def test_repo_summary_keeps_baseline_messages(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    app = Path(__file__).parent / "fixtures" / "sample-app"
    baseline = tmp_path / "baseline.json"
    terminal = Terminal()
    monkeypatch.setattr(sys, "stdout", terminal)

    assert main(["repo", str(app), "--write-baseline", str(baseline)]) == 0
    assert terminal.getvalue().count("\nSummary\n") == 1
    assert terminal.getvalue().splitlines()[-1] == f"Baseline with 5 item(s) written to {baseline}"
    terminal.seek(0)
    terminal.truncate()
    assert main(["repo", str(app), "--baseline", str(baseline)]) == 0
    assert terminal.getvalue().count("\nSummary\n") == 1
    assert terminal.getvalue().splitlines()[-1] == "0 new item(s) compared with the baseline"


def test_repo_colors_high_findings_and_dims_paths(monkeypatch: pytest.MonkeyPatch) -> None:
    app = Path(__file__).parent / "fixtures" / "sample-app"
    terminal = Terminal()
    monkeypatch.setattr(sys, "stdout", terminal)

    assert main(["repo", str(app)]) == 1
    high = next(line for line in terminal.getvalue().splitlines() if "[high]" in line)
    assert high.startswith("  \033[1;31m✗ \033[0m\033[2m")
    assert "\033[1;31m[high]" in high
    assert "\033[1mCrypto agility:\033[0m" in terminal.getvalue()


@pytest.mark.parametrize("opt_out", ["NO_COLOR", "--no-color"])
def test_repo_opt_out_preserves_plain_terminal_output(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], opt_out: str
) -> None:
    app = Path(__file__).parent / "fixtures" / "sample-app"
    assert main(["repo", str(app)]) == 1
    piped = capsys.readouterr().out

    terminal = Terminal()
    monkeypatch.setattr(sys, "stdout", terminal)
    args = ["repo", str(app)]
    if opt_out == "NO_COLOR":
        monkeypatch.setenv("NO_COLOR", "1")
    else:
        args.append(opt_out)
    assert main(args) == 1

    # The existing terminal-only summary is independent of color opt-out.
    before_summary, _, after_summary = terminal.getvalue().partition("\n" + "─" * 40 + "\nSummary\n")
    assert after_summary
    assert before_summary + after_summary.splitlines(keepends=True)[4] == piped


def test_repo_decorates_library_and_runtime_statuses(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    fixtures = Path(__file__).parent / "fixtures" / "lockfiles"
    (tmp_path / "requirements.txt").write_text((fixtures / "requirements.txt").read_text())
    (tmp_path / ".nvmrc").write_text("v22.11.0\n")
    terminal = Terminal()
    monkeypatch.setattr(sys, "stdout", terminal)

    assert main(["repo", str(tmp_path)]) == 1
    output = terminal.getvalue()
    assert "\033[1mCrypto libraries:\033[0m" in output
    assert "\033[1mRuntimes:\033[0m" in output
    assert "\033[33m✗ " in output
    assert "\033[2m(.nvmrc)\033[0m" in output
    assert "\033[2msource: " in output
