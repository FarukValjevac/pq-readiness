"""Baseline: findings already accepted, so a check fails only on new ones.

Fingerprints ignore line numbers, so unrelated edits that move code don't turn old findings into new ones.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from .libraries import Library
from .scanner import Finding


def fingerprint(item: Finding | Library) -> str:
    if isinstance(item, Finding):
        key = f"code|{item.rule.id}|{item.path}|{' '.join(item.snippet.split())}"
    else:
        key = f"lib|{item.ecosystem}|{item.name}|{item.status}"
    return hashlib.sha256(key.encode()).hexdigest()[:16]


def write(path: Path, findings: list[Finding], libraries: list[Library]) -> None:
    prints = sorted({fingerprint(f) for f in findings} | {fingerprint(lib) for lib in libraries if lib.needs_action})
    path.write_text(json.dumps({"version": 1, "fingerprints": prints}, indent=2) + "\n")


def read(path: Path) -> set[str]:
    return set(json.loads(path.read_text()).get("fingerprints", []))
