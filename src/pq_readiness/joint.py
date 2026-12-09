"""JSON for the joint report with stackexpiry: one item per thing that is affected, with the deadlines that apply.

The format is shared with stackexpiry, which reads it (`stackexpiry report`). Every item has the same fields, `null`
when empty; values are lowercase kebab-case. Deadlines are referenced by id only: their date, status and source live
in `deadlines.yaml`. Like `deadlines.yaml`, `schema_version` changes only for breaking changes; readers ignore
unknown fields.
"""

from __future__ import annotations

import re
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

from . import __version__
from .deadlines import upcoming_for_algorithm, upcoming_for_key
from .keys import LEAK_FIX, KeyItem
from .libraries import Library
from .report import Assessment, Verdict
from .runtimes import Runtime
from .scanner import Finding
from .tls import GroupKind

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
    purl: str | None = None,
    runtime_id: str | None = None,
) -> Item:
    return {
        "system": system,
        "repository": None,
        "check": check,
        "verdict": verdict,
        "severity": severity,
        "algorithm": algorithm,
        "component": component,
        "location": {"file": location[0], "line": location[1]} if location else None,
        "deadline_ids": deadline_ids or [],
        "fix": fix or None,
        "status": status,
        "purl": purl,
        "runtime_id": runtime_id,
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
    repository: str | None = None,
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
                purl=lib.purl,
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
                runtime_id=r.name,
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
    for entry in items:
        entry["repository"] = repository
    return items


VERDICTS = {
    Verdict.READY: "ready",
    Verdict.ACTION_NEEDED: "needs-action",
    Verdict.PARTLY_READY: "partly-ready",
    Verdict.NOT_READY: "not-ready",
    Verdict.ERROR: "error",
}


def domain_items(assessments: list[Assessment], today: date, horizon: int = 365) -> list[Item]:
    """Per domain a key-exchange item and a certificate-chain item, both carrying the domain's verdict."""
    items: list[Item] = []
    for a in assessments:
        verdict = VERDICTS[a.verdict]
        result = a.probe
        if result is None:
            reason = a.reasons[0] if a.reasons else "no answer"
            fix = f"Check that the domain answers over TLS ({reason})."
            items.append(
                item(a.target, "tls-key-exchange", severity="high", status="needs-action", fix=fix, verdict=verdict)
            )
            continue
        kind = result.group_kind
        fixes = []
        severity = "low"
        if kind is GroupKind.PRE_STANDARD_PQ:
            fixes.append("Move from the pre-standard Kyber draft to X25519MLKEM768.")
            severity = "medium"
        elif kind not in (GroupKind.HYBRID_PQ, GroupKind.PQ):
            fixes.append("Enable a hybrid group such as X25519MLKEM768: recorded traffic can be decrypted later.")
            severity = "high"
        if result.tls_version != "TLSv1.3":
            fixes.append("Enable TLS 1.3; post-quantum key exchange requires it.")
            severity = "high" if severity == "high" else "medium"
        items.append(
            item(
                a.target,
                "tls-key-exchange",
                severity=severity,
                status="needs-action" if fixes else "ok",
                algorithm=result.group,
                component=result.tls_version,
                fix=" ".join(fixes),
                verdict=verdict,
            )
        )
        vulnerable = [c for c in a.certificates if c.quantum_vulnerable]
        due = [d for d, _ in a.upcoming if d.days_left(today) <= horizon]
        chain_fixes = [] if result.certificate_verified else ["Fix the certificate chain: it could not be verified."]
        chain_fixes += [due[0].fix] if due else []
        first = a.upcoming[0][1] if a.upcoming else (vulnerable[0] if vulnerable else None)
        items.append(
            item(
                a.target,
                "certificate-chain",
                severity="medium" if chain_fixes else "low",
                status="needs-action" if chain_fixes else "ok",
                algorithm=f"{first.key_type} {first.key_detail}".strip() if first else None,
                component=first.subject if first else None,
                deadline_ids=list(dict.fromkeys(d.id for d, _ in a.upcoming)),
                fix=" ".join(chain_fixes),
                verdict=verdict,
            )
        )
    return items


_ORIGIN = re.compile(r'^\[remote\s+"origin"\]\s*$')
_SECTION = re.compile(r"^\[")
_URL = re.compile(r"^url\s*=\s*(.+?)\s*$")
_SCP = re.compile(r"^(?:[^@/]+@)?([^:/]+):(.+)$")


def normalise_remote(url: str) -> str | None:
    """`host/owner/repo` in lowercase, without scheme, user info, credentials, port or `.git`; None if not a host."""
    url = url.strip()
    if "://" in url:
        parts = urlsplit(url)
        host, path = parts.hostname, parts.path
    elif match := _SCP.match(url):
        host, path = match.group(1), match.group(2)
    else:
        return None
    path = path.strip("/").removesuffix(".git").strip("/")
    if not host or not path:
        return None
    return f"{host}/{path}".lower()


def repository_name(folder: Path) -> str | None:
    """The normalised `origin` remote of the git root that contains `folder`, read locally from `.git/config`."""
    for root in (folder.resolve(), *folder.resolve().parents):
        dot_git = root / ".git"
        if dot_git.is_file():
            pointer = dot_git.read_text(errors="replace").strip().removeprefix("gitdir:").strip()
            gitdir = (root / pointer).resolve()
            common = gitdir / "commondir"
            dot_git = (gitdir / common.read_text().strip()).resolve() if common.is_file() else gitdir
        if not dot_git.is_dir():
            continue
        config = dot_git / "config"
        if not config.is_file():
            return None
        in_origin = False
        for line in config.read_text(errors="replace").splitlines():
            line = line.strip()
            if _SECTION.match(line):
                in_origin = bool(_ORIGIN.match(line))
            elif in_origin and (match := _URL.match(line)):
                return normalise_remote(match.group(1))
        return None
    return None
