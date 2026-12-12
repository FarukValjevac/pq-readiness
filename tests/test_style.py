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
    assert "\033[" not in capsys.readouterr().out
