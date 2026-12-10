import io
from pathlib import Path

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


def test_styles_a_terminal() -> None:
    assert style.enabled(Terminal())
    assert style.color("high", "high", Terminal()) == "\033[1;31mhigh\033[0m"
    assert style.symbol("ok", Terminal()) == "✓ "


def test_stays_plain_without_a_terminal() -> None:
    assert not style.enabled(io.StringIO())
    assert style.color("high", "high", io.StringIO()) == "high"
    assert style.symbol("action", io.StringIO()) == ""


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
