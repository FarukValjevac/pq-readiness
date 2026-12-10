"""Where generated files go: one folder that ignores itself in Git.

- `--out DIR`: files go into DIR; explicit file names are used as given.
- `PQ_READINESS_OUT` set (and no `--out`): every run is collected in `$PQ_READINESS_OUT/YYYY-MM-DD/`, including
  relative file names such as `--markdown report.md`; only absolute paths are used as given.
- Otherwise: `reports/` in the current folder; explicit file names are used as given.
"""

from __future__ import annotations

import os
from datetime import date
from pathlib import Path

DEFAULT_FOLDER = Path("reports")
ENV_FOLDER = "PQ_READINESS_OUT"


def collection_folder() -> Path | None:
    """`PQ_READINESS_OUT` (with `~` expanded), if set."""
    value = os.environ.get(ENV_FOLDER, "").strip()
    return Path(value).expanduser() if value else None


def default_folder(today: date | None = None) -> Path:
    """Today's subfolder of `PQ_READINESS_OUT` if set, otherwise `reports/`."""
    collection = collection_folder()
    return collection / (today or date.today()).isoformat() if collection else DEFAULT_FOLDER


def target(folder: Path | None, explicit: str | None, default_name: str) -> Path:
    """The path to write one output to; creates its folder with a self-ignoring `.gitignore` when it chooses it."""
    name = Path(explicit) if explicit else None
    if name and (folder is not None or name.is_absolute() or collection_folder() is None):
        name.parent.mkdir(parents=True, exist_ok=True)
        return name
    base = folder or default_folder()
    base.mkdir(parents=True, exist_ok=True)
    ignore = base / ".gitignore"
    if not ignore.exists():
        ignore.write_text("# Created by pq-readiness: reports are never committed.\n*\n")
    path = base / (name or default_name)
    path.parent.mkdir(parents=True, exist_ok=True)
    return path
