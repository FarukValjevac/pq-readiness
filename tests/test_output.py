from datetime import date
from pathlib import Path

import pytest

from pq_readiness.cli import main
from pq_readiness.output import default_folder, target


def test_default_goes_to_a_self_ignoring_folder(tmp_path: Path) -> None:
    path = target(tmp_path / "reports", None, "x-report.md")
    assert path == tmp_path / "reports" / "x-report.md"
    assert (tmp_path / "reports" / ".gitignore").read_text().strip().endswith("*")


def test_explicit_path_is_respected(tmp_path: Path) -> None:
    assert target(tmp_path / "reports", "out/custom.sarif", "x.sarif") == Path("out/custom.sarif")
    assert not (tmp_path / "reports").exists()


def test_environment_collects_runs_by_date(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("PQ_READINESS_OUT", str(tmp_path / "material"))
    today = date.today().isoformat()
    assert target(None, None, "x-report.md") == tmp_path / "material" / today / "x-report.md"
    assert (tmp_path / "material" / today / ".gitignore").exists()


def test_relative_file_names_are_collected_too(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("PQ_READINESS_OUT", str(tmp_path / "material"))
    path = target(None, "sub/report.md", "x-report.md")
    assert path == tmp_path / "material" / date.today().isoformat() / "sub" / "report.md"
    assert path.parent.is_dir()


def test_absolute_file_names_and_out_win(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("PQ_READINESS_OUT", str(tmp_path / "material"))
    assert target(None, str(tmp_path / "abs.md"), "x.md") == tmp_path / "abs.md"
    assert target(tmp_path / "chosen", None, "x.sarif") == tmp_path / "chosen" / "x.sarif"
    assert target(tmp_path / "chosen", "rel.sarif", "x.sarif") == Path("rel.sarif")
    assert not (tmp_path / "material").exists()


def test_default_folder_uses_the_given_day(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("PQ_READINESS_OUT", "~/material")
    assert default_folder(date(2027, 3, 15)) == Path.home() / "material" / "2027-03-15"


def test_without_environment_reports_is_the_default() -> None:
    assert target(None, None, "x.md") == Path("reports") / "x.md"
    assert target(None, "report.md", "x.md") == Path("report.md")


def test_cli_collects_every_file_of_a_run(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("PQ_READINESS_OUT", str(tmp_path / "material"))
    (tmp_path / "app").mkdir()
    main(["repo", str(tmp_path / "app"), "--markdown", "report.md", "--cbom", "--sarif"])
    day = tmp_path / "material" / date.today().isoformat()
    assert {p.name for p in day.iterdir()} == {".gitignore", "report.md", "app.cbom.json", "app.sarif"}
    assert not Path("reports").exists() and not Path("report.md").exists()


def test_cli_creates_the_folder_of_an_explicit_json_path(tmp_path: Path) -> None:
    (tmp_path / "app").mkdir()
    main(["repo", str(tmp_path / "app"), "--json", "new-folder/repo.json"])
    assert (tmp_path / "new-folder" / "repo.json").is_file()
    assert not (tmp_path / "new-folder" / ".gitignore").exists()
