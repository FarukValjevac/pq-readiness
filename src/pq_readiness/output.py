"""Where generated files go: one `reports/` folder that ignores itself in Git.

The folder is, in this order: `--out`, the environment variable `PQ_READINESS_OUT`, or `reports/` in the current
folder. An explicit file name for a single output always wins.
"""

from __future__ import annotations

import os
from pathlib import Path

DEFAULT_FOLDER = Path("reports")
ENV_FOLDER = "PQ_READINESS_OUT"


def default_folder() -> Path:
    """`PQ_READINESS_OUT` (with `~` expanded) if set, otherwise `reports/`."""
    value = os.environ.get(ENV_FOLDER, "").strip()
    return Path(value).expanduser() if value else DEFAULT_FOLDER


def target(folder: Path | None, explicit: str | None, default_name: str) -> Path:
    """An explicit path is used as given; otherwise the file goes into the reports folder."""
    if explicit:
        return Path(explicit)
    folder = folder or default_folder()
    folder.mkdir(parents=True, exist_ok=True)
    ignore = folder / ".gitignore"
    if not ignore.exists():
        ignore.write_text("# Created by pq-readiness: reports are never committed.\n*\n")
    return folder / default_name
