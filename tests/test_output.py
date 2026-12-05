from pathlib import Path

from pq_readiness.output import target


def test_default_goes_to_a_self_ignoring_folder(tmp_path: Path) -> None:
    path = target(tmp_path / "reports", None, "x-report.md")
    assert path == tmp_path / "reports" / "x-report.md"
    assert (tmp_path / "reports" / ".gitignore").read_text().strip().endswith("*")


def test_explicit_path_is_respected(tmp_path: Path) -> None:
    assert target(tmp_path / "reports", "out/custom.sarif", "x.sarif") == Path("out/custom.sarif")
    assert not (tmp_path / "reports").exists()
