"""Scan a folder line by line with the rules."""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

from .rules import Rule

SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "__pycache__", "dist", "build", "target", "bin", "obj", ".idea"}
MAX_BYTES = 1_000_000


@dataclass(frozen=True)
class Finding:
    rule: Rule
    path: str
    line: int
    snippet: str


def files(root: Path) -> Iterator[Path]:
    """Text files under root, skipping dependency and build folders, binaries and very large files."""
    for path in sorted(root.rglob("*")):
        if any(part in SKIP_DIRS for part in path.relative_to(root).parts) or not path.is_file():
            continue
        if path.stat().st_size > MAX_BYTES:
            continue
        with path.open("rb") as f:
            if b"\0" in f.read(8192):
                continue
        yield path


def scan(root: Path, rules: list[Rule]) -> list[Finding]:
    findings: list[Finding] = []
    for path in files(root):
        active = [r for r in rules if r.applies_to(path)]
        if not active:
            continue
        rel = path.relative_to(root).as_posix()
        for number, text in enumerate(path.read_text(errors="replace").splitlines(), 1):
            for rule in active:
                if any(p.search(text) for p in rule.patterns):
                    findings.append(Finding(rule, rel, number, text.strip()[:160]))
    return findings
