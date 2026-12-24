"""Rules: what cryptography to look for in code, written as YAML so new algorithms need no code changes.

A rule file holds a list of rules:

    - id: jwt-rs256                    # unique, kebab-case
      title: JWT signed with RS256
      algorithm: RSA                    # RSA, ECDSA, ECDH, DH, DSA, EdDSA, X25519, …
      category: signature               # key-exchange | signature | certificate | key | protocol
      severity: medium                  # high | medium | low
      files: ["*.py", "*.ts"]           # glob patterns matched against the file name; omit for all text files
      patterns: ['["'']RS256["'']']     # Python regular expressions, matched per line
      fix: Plan a move to ML-DSA once …
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from importlib import resources
from pathlib import Path
from typing import Any

import yaml

CATEGORIES = ("key-exchange", "signature", "certificate", "key", "protocol")
SEVERITIES = ("high", "medium", "low")
_ID = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


class RuleError(ValueError):
    """A rule file is invalid; the message names the file and the rule."""


@dataclass(frozen=True)
class Rule:
    id: str
    title: str
    algorithm: str
    category: str
    severity: str
    files: tuple[str, ...]
    patterns: tuple[re.Pattern[str], ...]
    fix: str
    source: str

    def applies_to(self, path: Path) -> bool:
        return not self.files or any(path.match(glob) for glob in self.files)


_REQUIRED = ("id", "title", "algorithm", "category", "severity", "patterns", "fix")


def _parse_rule(raw: Any, source: str) -> Rule:
    if not isinstance(raw, dict):
        raise RuleError(f"{source}: every rule must be a mapping")
    where = f"{source}: rule {raw.get('id', '?')!r}"
    missing = [key for key in _REQUIRED if not raw.get(key)]
    if missing:
        raise RuleError(f"{where} is missing {', '.join(missing)}")
    unknown = set(raw) - {*_REQUIRED, "files"}
    if unknown:
        raise RuleError(f"{where} has unknown keys: {', '.join(sorted(unknown))}")
    if not _ID.match(str(raw["id"])):
        raise RuleError(f"{where}: id must be lowercase kebab-case")
    if raw["category"] not in CATEGORIES:
        raise RuleError(f"{where}: category must be one of {', '.join(CATEGORIES)}")
    if raw["severity"] not in SEVERITIES:
        raise RuleError(f"{where}: severity must be one of {', '.join(SEVERITIES)}")
    patterns: list[re.Pattern[str]] = []
    for pattern in raw["patterns"]:
        try:
            patterns.append(re.compile(str(pattern)))
        except re.error as error:
            raise RuleError(f"{where}: invalid pattern {pattern!r}: {error}") from error
    return Rule(
        id=str(raw["id"]),
        title=str(raw["title"]),
        algorithm=str(raw["algorithm"]),
        category=str(raw["category"]),
        severity=str(raw["severity"]),
        files=tuple(str(f) for f in raw.get("files") or ()),
        patterns=tuple(patterns),
        fix=" ".join(str(raw["fix"]).split()),
        source=source,
    )


def parse_rules(text: str, source: str) -> list[Rule]:
    try:
        data = yaml.safe_load(text)
    except yaml.YAMLError as error:
        raise RuleError(f"{source}: not valid YAML: {error}") from error
    if data is None:  # an empty YAML document contains no rules
        return []
    if not isinstance(data, list):
        raise RuleError(f"{source}: a rule file must contain a list of rules")
    return [_parse_rule(raw, source) for raw in data]


def load_rules(extra: list[Path] | None = None) -> list[Rule]:
    """The built-in rules (package folder `rules/`) plus any extra rule files; ids must be unique."""
    rules: list[Rule] = []
    for file in sorted(resources.files("pq_readiness").joinpath("rules").iterdir(), key=lambda f: f.name):
        if file.name.endswith((".yaml", ".yml")):
            rules += parse_rules(file.read_text(), f"rules/{file.name}")
    for path in extra or []:
        try:
            rules += parse_rules(path.read_text(), str(path))
        except RuleError:
            raise
        except (OSError, ValueError, TypeError) as error:
            raise RuleError(f"{path}: {error}") from error
    seen: dict[str, str] = {}
    for rule in rules:
        if rule.id in seen:
            raise RuleError(f"rule id {rule.id!r} is defined in {seen[rule.id]} and {rule.source}")
        seen[rule.id] = rule.source
    return rules
