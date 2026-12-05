from pathlib import Path

import pytest

from pq_readiness.cli import main
from pq_readiness.output import target


def test_default_goes_to_a_self_ignoring_folder(tmp_path: Path) -> None:
    path = target(tmp_path / "reports", None, "x-report.md")
    assert path == tmp_path / "reports" / "x-report.md"
    assert (tmp_path / "reports" / ".gitignore").read_text().strip().endswith("*")


def test_explicit_path_is_respected(tmp_path: Path) -> None:
    assert target(tmp_path / "reports", "out/custom.sarif", "x.sarif") == Path("out/custom.sarif")
    assert not (tmp_path / "reports").exists()


def test_environment_sets_the_default_folder(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("PQ_READINESS_OUT", str(tmp_path / "material"))
    assert target(None, None, "x-report.md") == tmp_path / "material" / "x-report.md"
    assert (tmp_path / "material" / ".gitignore").exists()


def test_out_wins_over_the_environment(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("PQ_READINESS_OUT", str(tmp_path / "material"))
    assert target(tmp_path / "chosen", None, "x.sarif") == tmp_path / "chosen" / "x.sarif"
    assert not (tmp_path / "material").exists()


def test_without_environment_reports_is_the_default(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("PQ_READINESS_OUT", raising=False)
    assert target(None, None, "x.md") == Path("reports") / "x.md"


def test_cli_uses_the_environment(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("PQ_READINESS_OUT", str(tmp_path / "material"))
    (tmp_path / "app").mkdir()
    main(["repo", str(tmp_path / "app")])
    assert (tmp_path / "material" / "app-report.md").exists()
    assert not Path("reports").exists()
