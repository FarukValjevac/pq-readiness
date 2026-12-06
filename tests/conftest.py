from pathlib import Path

import pytest


@pytest.fixture(autouse=True)
def run_in_tmp(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Commands write into ./reports; keep that out of the repository and ignore the user's PQ_READINESS_OUT."""
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("PQ_READINESS_OUT", raising=False)
