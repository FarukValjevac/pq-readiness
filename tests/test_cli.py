import pytest

from pq_readiness import __version__
from pq_readiness.cli import build_parser, main


def test_help_lists_both_commands(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as exit_info:
        main(["--help"])
    assert exit_info.value.code == 0
    out = capsys.readouterr().out
    assert "domain" in out and "repo" in out


def test_version(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit):
        main(["--version"])
    assert __version__ in capsys.readouterr().out


def test_domain_needs_a_host() -> None:
    with pytest.raises(SystemExit) as exit_info:
        build_parser().parse_args(["domain"])
    assert exit_info.value.code == 2


def test_repo_defaults_to_current_folder() -> None:
    assert build_parser().parse_args(["repo"]).path == "."
