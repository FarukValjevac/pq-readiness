from pathlib import Path

import pytest


@pytest.fixture(autouse=True)
def run_in_tmp(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Commands write into ./reports; keep that out of the repository during tests."""
    monkeypatch.chdir(tmp_path)
