"""JSON for the joint report with stackexpiry: one item per thing that is affected, with the deadlines that apply.

The format is shared with stackexpiry, which reads it (`stackexpiry report`). Every item has the same fields, `null`
when empty; values are lowercase kebab-case. Deadlines are referenced by id only: their date, status and source live
in `deadlines.yaml`. Like `deadlines.yaml`, `schema_version` changes only for breaking changes; readers ignore
unknown fields.
"""

from __future__ import annotations

from datetime import UTC, date, datetime
from typing import Any

from . import __version__
from .deadlines import upcoming_for_algorithm, upcoming_for_key
from .keys import LEAK_FIX, KeyItem
from .libraries import Library
from .runtimes import Runtime
from .scanner import Finding

SCHEMA_VERSION = 1
Item = dict[str, Any]


def item(
    system: str,
    check: str,
    *,
    severity: str,
    status: str,
    algorithm: str | None = None,
    component: str | None = None,
    location: tuple[str, int | None] | None = None,
    deadline_ids: list[str] | None = None,
    fix: str | None = None,
    verdict: str | None = None,
) -> Item:
    return {
        "system": system,
        "check": check,
        "verdict": verdict,
        "severity": severity,
        "algorithm": algorithm,
        "component": component,
        "location": {"file": location[0], "line": location[1]} if location else None,
        "deadline_ids": deadline_ids or [],
        "fix": fix or None,
        "status": status,
    }


def document(items: list[Item], now: datetime | None = None) -> dict[str, Any]:
    generated = (now or datetime.now(UTC)).astimezone(UTC).isoformat(timespec="seconds").replace("+00:00", "Z")
    return {
        "schema_version": SCHEMA_VERSION,
        "tool": "pq-readiness",
        "version": __version__,
        "generated": generated,
        "items": items,
    }


def repo_items(
    system: str,
    findings: list[Finding],
    libraries: list[Library],
    keys: list[KeyItem],
    runtimes: list[Runtime],
    today: date,
) -> list[Item]:
    """Code findings need action; libraries, runtimes and keys only when the report says so."""
    items = [
        item(
            system,
            f.rule.id,
            severity=f.rule.severity,
            status="needs-action",
            algorithm=f.rule.algorithm,
            location=(f.path, f.line),
            deadline_ids=[d.id for d in upcoming_for_algorithm(f.rule.algorithm, today)],
            fix=f.rule.fix,
        )
        for f in findings
    ]
    for lib in libraries:
        items.append(
            item(
                system,
                "library",
                severity="medium" if lib.needs_action else "low",
                status="needs-action" if lib.needs_action else "ok",
                component=f"{lib.name} {lib.version}",
                location=(lib.file, None),
                fix=lib.action,
            )
        )
    for r in runtimes:
        items.append(
            item(
                system,
                "runtime",
                severity="medium" if r.needs_action else "low",
                status="needs-action" if r.needs_action else "ok",
                component=f"{r.label} {r.version}",
                location=(r.file, None),
                fix=r.action,
            )
        )
    for k in keys:
        items.append(
            item(
                system,
                "key-file",
                severity=k.severity,
                status="needs-action" if k.leak else "ok",
                algorithm=k.key,
                component=k.kind,
                location=(k.path, None),
                deadline_ids=[d.id for d in upcoming_for_key(k.algorithm, k.detail, today)],
                fix=LEAK_FIX if k.leak else None,
            )
        )
    return items
