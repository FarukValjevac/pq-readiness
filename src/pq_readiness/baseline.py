"""Baseline: findings already accepted, so a check fails only on new ones.

Fingerprints ignore line numbers, so unrelated edits that move code don't turn old findings into new ones.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from .keys import KeyItem
from .libraries import Library
from .runtimes import Runtime
from .scanner import Finding


def fingerprint(item: Finding | Library | KeyItem | Runtime) -> str:
    if isinstance(item, Finding):
        key = f"code|{item.rule.id}|{item.path}|{' '.join(item.snippet.split())}"
    elif isinstance(item, KeyItem):  # metadata only, never key material
        key = f"key|{item.path}|{item.kind}|{item.key}|{item.subject}"
    elif isinstance(item, Runtime):
        key = f"runtime|{item.name}|{item.file}|{item.version}"
    else:
        key = f"lib|{item.ecosystem}|{item.name}|{item.status}"
    return hashlib.sha256(key.encode()).hexdigest()[:16]


def write(
    path: Path,
    findings: list[Finding],
    libraries: list[Library],
    keys: list[KeyItem] | None = None,
    runtimes: list[Runtime] | None = None,
) -> None:
    prints = sorted(
        {fingerprint(f) for f in findings}
        | {fingerprint(lib) for lib in libraries if lib.needs_action}
        | {fingerprint(k) for k in keys or [] if k.leak}
        | {fingerprint(r) for r in runtimes or [] if r.needs_action}
    )
    path.write_text(json.dumps({"version": 1, "fingerprints": prints}, indent=2) + "\n")


def read(path: Path) -> set[str]:
    data = json.loads(path.read_text())
    if not isinstance(data, dict) or not isinstance(data.get("fingerprints"), list):
        raise ValueError("baseline must contain a fingerprints list")
    if not all(isinstance(item, str) for item in data["fingerprints"]):
        raise ValueError("baseline fingerprints must be strings")
    return set(data["fingerprints"])
