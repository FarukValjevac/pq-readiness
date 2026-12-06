"""SARIF 2.1.0 for GitHub code scanning: one result per code finding and per library that needs action."""

from __future__ import annotations

from typing import Any

from . import __version__
from .keys import LEAK_FIX, KeyItem
from .libraries import Library
from .runtimes import Runtime
from .scanner import Finding

_LEVEL = {"high": "error", "medium": "warning", "low": "note"}
_SECURITY_SEVERITY = {"high": "8.0", "medium": "5.0", "low": "2.0"}


def _result(rule_id: str, level: str, message: str, uri: str, line: int) -> dict[str, Any]:
    return {
        "ruleId": rule_id,
        "level": level,
        "message": {"text": message},
        "locations": [{"physicalLocation": {"artifactLocation": {"uri": uri}, "region": {"startLine": line}}}],
    }


def build_sarif(
    findings: list[Finding],
    libraries: list[Library] | None = None,
    keys: list[KeyItem] | None = None,
    runtimes: list[Runtime] | None = None,
) -> dict[str, Any]:
    rules: dict[str, dict[str, Any]] = {}
    results = []
    for f in findings:
        r = f.rule
        rules.setdefault(
            r.id,
            {
                "id": r.id,
                "name": r.title,
                "shortDescription": {"text": r.title},
                "help": {"text": r.fix},
                "properties": {
                    "tags": ["security", "post-quantum", r.category],
                    "security-severity": _SECURITY_SEVERITY[r.severity],
                },
            },
        )
        results.append(_result(r.id, _LEVEL[r.severity], f"{r.title} ({r.algorithm}). {r.fix}", f.path, f.line))
    for lib in libraries or []:
        if not lib.needs_action:
            continue
        rule_id = f"library-{lib.status}"
        rules.setdefault(
            rule_id,
            {
                "id": rule_id,
                "name": "Crypto library without post-quantum support"
                if lib.status == "classical-only"
                else "Crypto library to upgrade",
                "shortDescription": {"text": f"Crypto library: {lib.status}"},
                "help": {"text": "Upgrade to the version named in the result or move to the replacement it names."},
                "properties": {"tags": ["security", "post-quantum", "dependency"], "security-severity": "5.0"},
            },
        )
        message = f"{lib.name} {lib.version}: {lib.note}. {lib.action} Source: {lib.source}"
        results.append(_result(rule_id, "warning", message, lib.file, 1))
    for runtime in runtimes or []:
        if not runtime.needs_action:
            continue
        rules.setdefault(
            "runtime-upgrade",
            {
                "id": "runtime-upgrade",
                "name": "Runtime without ML-KEM / ML-DSA",
                "shortDescription": {"text": "Runtime version without post-quantum algorithms"},
                "help": {
                    "text": "Upgrade the runtime to the first version with ML-KEM and ML-DSA in its standard library."
                },
                "properties": {"tags": ["security", "post-quantum", "runtime"], "security-severity": "5.0"},
            },
        )
        message = f"{runtime.label} {runtime.version}. {runtime.action} Source: {runtime.source}"
        results.append(_result("runtime-upgrade", "warning", message, runtime.file, 1))
    for key in keys or []:
        if not key.leak:
            continue
        rules.setdefault(
            "private-key-in-repository",
            {
                "id": "private-key-in-repository",
                "name": "Private key in the repository",
                "shortDescription": {"text": "Private key in the repository"},
                "help": {"text": LEAK_FIX},
                "properties": {"tags": ["security", "post-quantum", "key"], "security-severity": "8.0"},
            },
        )
        results.append(_result("private-key-in-repository", "error", f"{key.label}. {LEAK_FIX}", key.path, 1))
    return {
        "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
        "version": "2.1.0",
        "runs": [
            {
                "tool": {
                    "driver": {
                        "name": "pq-readiness",
                        "version": __version__,
                        "informationUri": "https://github.com/FarukValjevac/pq-readiness",
                        "rules": list(rules.values()),
                    }
                },
                "results": results,
            }
        ],
    }
