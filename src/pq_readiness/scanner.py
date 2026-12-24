"""Scan a folder line by line with the rules."""

from __future__ import annotations

from collections.abc import Iterator, Sequence
from dataclasses import dataclass
from fnmatch import fnmatchcase
from pathlib import Path

from .progress import Progress
from .rules import Rule

SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "__pycache__", "dist", "build", "target", "bin", "obj", ".idea"}
MAX_BYTES = 1_000_000


@dataclass(frozen=True)
class Finding:
    rule: Rule
    path: str
    line: int
    snippet: str


def excluded(rel: str, patterns: Sequence[str]) -> bool:
    """Whether a path relative to the scanned folder, or a folder above it, matches an --exclude pattern.

    Patterns are globs on the relative path with `/` as separator; `*` and `**` also match `/`, and a pattern that
    matches a folder excludes everything under it.
    """
    parts = rel.split("/")
    prefixes = ["/".join(parts[:end]) for end in range(1, len(parts) + 1)]
    return any(fnmatchcase(prefix, pattern) for pattern in patterns for prefix in prefixes)


def normalise_patterns(patterns: Sequence[str]) -> list[str]:
    return [p.strip().removeprefix("./").rstrip("/") for p in patterns if p.strip().removeprefix("./").rstrip("/")]


def files(root: Path, binary: bool = False, exclude: Sequence[str] = ()) -> Iterator[Path]:
    """Files under root, skipping dependency and build folders, excluded paths, very large files and binaries."""
    patterns = normalise_patterns(exclude)
    for path in sorted(root.rglob("*")):
        rel = path.relative_to(root)
        if any(part in SKIP_DIRS for part in rel.parts) or not path.is_file():
            continue
        if patterns and excluded(rel.as_posix(), patterns):
            continue
        if path.stat().st_size > MAX_BYTES:
            continue
        if not binary:
            with path.open("rb") as f:
                if b"\0" in f.read(8192):
                    continue
        yield path


def scan(root: Path, rules: list[Rule], exclude: Sequence[str] = (), progress: Progress | None = None) -> list[Finding]:
    """Findings in the files under root; `progress` gets the number of files done and the total before each file."""
    findings: list[Finding] = []
    paths = list(files(root, exclude=exclude))
    for done, path in enumerate(paths):
        if progress:
            progress(done, len(paths))
        active = [r for r in rules if r.applies_to(path)]
        if not active:
            continue
        try:
            lines = path.read_text(errors="replace").splitlines()
        except FileNotFoundError:  # deleted since the files were listed
            continue
        rel = path.relative_to(root).as_posix()
        for number, text in enumerate(lines, 1):
            for rule in active:
                if any(p.search(text) for p in rule.patterns):
                    findings.append(Finding(rule, rel, number, text.strip()[:160]))
    return findings


# Most urgent first: data in transit can be recorded today and decrypted later ("harvest now, decrypt later");
# long-lived keys and certificates come next; signatures can only be forged once a quantum computer exists.
URGENCY = ("key-exchange", "key", "certificate", "signature", "protocol")
URGENCY_LABEL = {
    "key-exchange": "1. Key exchange: recorded traffic can be decrypted later",
    "key": "2. Long-lived keys",
    "certificate": "3. Certificates",
    "signature": "4. Signatures",
    "protocol": "5. Protocol settings",
}
_SEVERITY = {"high": 0, "medium": 1, "low": 2}


def rank(findings: list[Finding]) -> list[Finding]:
    """Findings ordered by urgency category, then severity, then location."""
    return sorted(findings, key=lambda f: (URGENCY.index(f.rule.category), _SEVERITY[f.rule.severity], f.path, f.line))
