"""Where generated files go: one `reports/` folder that ignores itself in Git."""

from __future__ import annotations

from pathlib import Path

DEFAULT_FOLDER = Path("reports")


def target(folder: Path, explicit: str | None, default_name: str) -> Path:
    """An explicit path is used as given; otherwise the file goes into the reports folder."""
    if explicit:
        return Path(explicit)
    folder.mkdir(parents=True, exist_ok=True)
    ignore = folder / ".gitignore"
    if not ignore.exists():
        ignore.write_text("# Created by pq-readiness: reports are never committed.\n*\n")
    return folder / default_name
