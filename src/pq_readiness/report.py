"""Turn probe and certificate results into a verdict per domain, and render reports."""

from __future__ import annotations

import sys
from collections import Counter
from dataclasses import dataclass, field
from datetime import UTC, date, datetime
from enum import IntEnum

from . import agility, style
from .certs import CertificateInfo, analyse_chain
from .deadlines import Deadline, upcoming_for_algorithm, upcoming_for_certificates, upcoming_for_key
from .keys import LEAK_FIX, KeyItem
from .libraries import Library, reviewed
from .runtimes import Runtime
from .scanner import URGENCY, URGENCY_LABEL, Finding
from .tls import GroupKind, ProbeResult


class Verdict(IntEnum):
    """Ordered from best to worst, so `max()` gives the worst verdict."""

    READY = 0
    ACTION_NEEDED = 1  # ready today, but a published deadline falls within the horizon
    PARTLY_READY = 2
    NOT_READY = 3
    ERROR = 4

    @property
    def label(self) -> str:
        return {0: "ready", 1: "ready, action needed", 2: "partly ready", 3: "not ready", 4: "error"}[self.value]


@dataclass(frozen=True)
class Assessment:
    target: str
    verdict: Verdict
    reasons: list[str]
    probe: ProbeResult | None = None
    certificates: list[CertificateInfo] = field(default_factory=list)
    upcoming: list[tuple[Deadline, CertificateInfo]] = field(default_factory=list)

    @property
    def verdict_text(self) -> str:
        if self.verdict is Verdict.ACTION_NEEDED and self.upcoming:
            return f"{self.verdict.label} by {self.upcoming[0][0].date.isoformat()}"
        return self.verdict.label


def assess(result: ProbeResult, today: date | None = None, horizon: int = 365) -> Assessment:
    """The verdict for one domain, with the reasons behind it.

    The key exchange decides: it is what "harvest now, decrypt later" targets. Certificates can't be post-quantum
    on the public web yet (no browser accepts ML-DSA certificates), so classical certificates are reported as a
    note, not counted against the domain.
    """
    certificates = analyse_chain(result.chain)
    kind = result.group_kind
    reasons: list[str] = []
    if kind in (GroupKind.HYBRID_PQ, GroupKind.PQ):
        verdict = Verdict.READY
        reasons.append(f"Key exchange {result.group} is {kind}.")
    elif kind is GroupKind.PRE_STANDARD_PQ:
        verdict = Verdict.PARTLY_READY
        reasons.append(f"Key exchange {result.group} is a pre-standard Kyber draft; move to X25519MLKEM768.")
    else:
        verdict = Verdict.NOT_READY
        reasons.append(
            f"Key exchange {result.group or 'unknown'} is {kind}: traffic recorded today could be decrypted later. "
            "Enable a hybrid group such as X25519MLKEM768."
        )
    if result.tls_version != "TLSv1.3":
        verdict = max(verdict, Verdict.PARTLY_READY)
        reasons.append(f"{result.tls_version} is in use; post-quantum key exchange requires TLS 1.3.")
    if not result.certificate_verified:
        verdict = max(verdict, Verdict.PARTLY_READY)
        reasons.append("The certificate chain could not be verified.")
    vulnerable = [c for c in certificates if c.quantum_vulnerable]
    if vulnerable:
        algorithms = sorted({f"{c.key_type} {c.key_detail}".strip() for c in vulnerable})
        reasons.append(
            f"Certificates use {', '.join(algorithms)} (quantum-vulnerable, as is all of today's web PKI); "
            "plan for ML-DSA certificates once browsers support them."
        )
    upcoming = upcoming_for_certificates(certificates, today or date.today())
    if verdict is Verdict.READY and any(d.days_left(today or date.today()) <= horizon for d, _ in upcoming):
        verdict = Verdict.ACTION_NEEDED
        first, cert = upcoming[0]
        reasons.append(f"Fine today, but must change by {first.date.isoformat()}: {first.title} ({cert.subject}).")
    return Assessment(f"{result.host}:{result.port}", verdict, reasons, result, certificates, upcoming)


def failed(target: str, error: str) -> Assessment:
    return Assessment(target, Verdict.ERROR, [error])


def worst(assessments: list[Assessment]) -> Verdict:
    return max((a.verdict for a in assessments), default=Verdict.READY)


_VERDICT_STYLE = {
    Verdict.READY: ("ok", "ok"),
    Verdict.ACTION_NEEDED: ("medium", "warning"),
    Verdict.PARTLY_READY: ("medium", "warning"),
    Verdict.NOT_READY: ("high", "action"),
    Verdict.ERROR: ("medium", "warning"),
}


def _certificate_line(cert: CertificateInfo, index: int, now: datetime) -> str:
    role = "leaf" if index == 0 else ("CA" if cert.is_ca else "chain")
    vulnerable = "  quantum-vulnerable" if cert.quantum_vulnerable else ""
    expiry = style.color(f"expires {cert.not_after:%Y-%m-%d} ({cert.days_left(now)} days)", "dim")
    return (
        f"{role:5}  {cert.subject}  {cert.key_type} {cert.key_detail}  {cert.signature_algorithm}  {expiry}{vulnerable}"
    )


def render_terminal(assessments: list[Assessment], now: datetime | None = None) -> str:
    now = now or datetime.now(UTC)
    lines: list[str] = []
    for a in assessments:
        color, marker = _VERDICT_STYLE[a.verdict]
        verdict_text = style.color(style.symbol(marker) + a.verdict_text.upper(), color)
        lines.append(f"{style.color(a.target, 'bold')}  {verdict_text}")
        if a.probe:
            p = a.probe
            source = style.color(f"via {p.method}", "dim")
            lines.append(f"  TLS     {p.tls_version}  {p.group or '?'}  ({p.group_kind})  {source}")
        lines += [f"  cert   {_certificate_line(c, i, now)}" for i, c in enumerate(a.certificates)]
        today = now.date()
        for d, cert in a.upcoming:
            verified = f"verified on {d.last_verified.isoformat()}"
            when = style.color(f"{d.date.isoformat()} ({d.days_left(today)} days, {d.status}, {verified})", "dim")
            lines.append(f"  upcoming {when}  {d.title}: {cert.subject} ({cert.key_type} {cert.key_detail})")
            lines.append(f"           fix: {d.fix}")
        lines += [f"  - {reason}" for reason in a.reasons]
        lines.append("")
    # Like the repository summary, keep this block terminal-only, independent of the color opt-out.
    if len(assessments) > 1 and sys.stdout.isatty():
        counts = Counter(a.verdict for a in assessments)
        lines += ["─" * 40, "Summary"]
        for verdict in Verdict:
            color, _ = _VERDICT_STYLE[verdict]
            lines.append(style.color(f"  {verdict.label + ':':22} {counts[verdict]}", color))
    return "\n".join(lines).rstrip() + "\n"


def _header(subject: str, now: datetime) -> list[str]:
    return [
        "# Post-quantum readiness report",
        "",
        f"{subject}, checked {now:%Y-%m-%d %H:%M} UTC with pq-readiness.",
        "",
    ]


def render_markdown(assessments: list[Assessment], now: datetime | None = None) -> str:
    now = now or datetime.now(UTC)
    lines = _header("Domains", now) + [
        "## Summary",
        "",
        "| Domain | Verdict | TLS | Key exchange |",
        "| --- | --- | --- | --- |",
    ]
    for a in assessments:
        p = a.probe
        tls_version, group = (p.tls_version or "?", f"{p.group or '?'} ({p.group_kind})") if p else ("", "")
        lines.append(f"| {a.target} | **{a.verdict_text}** | {tls_version} | {group} |")
    for a in assessments:
        lines += ["", f"## {a.target}: {a.verdict_text}", ""]
        lines += [f"- {reason}" for reason in a.reasons]
        if a.upcoming:
            lines += ["", "**Upcoming deadlines:** fine today, must change by the date.", ""]
            for d, cert in a.upcoming:
                key = f"{cert.key_type} {cert.key_detail}"
                meta = f"{d.status}, verified on {d.last_verified.isoformat()}"
                lines.append(f"- **{d.date.isoformat()}** ({meta}): {d.title}, affects {cert.subject} ({key}).")
                lines.append(f"  {d.fix} [Source]({d.source})")
        if a.certificates:
            lines += ["", "| Certificate | Role | Key | Signature | Expires |", "| --- | --- | --- | --- | --- |"]
            for i, c in enumerate(a.certificates):
                role = "leaf" if i == 0 else ("CA" if c.is_ca else "chain")
                key = f"{c.key_type} {c.key_detail}".strip()
                lines.append(f"| {c.subject} | {role} | {key} | {c.signature_algorithm} | {c.not_after:%Y-%m-%d} |")
    return "\n".join(lines) + "\n"


def _link(url: str) -> str:
    return f"[source]({url})" if url else ""


def render_repo_markdown(
    folder: str,
    findings: list[Finding],
    libraries: list[Library],
    now: datetime | None = None,
    *,
    keys: list[KeyItem] | None = None,
    runtimes: list[Runtime] | None = None,
) -> str:
    """Same layout as the domain report: summary table first, then details by urgency with fixes."""
    now = now or datetime.now(UTC)
    action = [lib for lib in libraries if lib.needs_action]
    lines = _header(f"Codebase `{folder}`", now) + ["## Summary", "", "| Area | Findings |", "| --- | --- |"]
    for category in URGENCY:
        count = sum(1 for f in findings if f.rule.category == category)
        if count:
            lines.append(f"| {URGENCY_LABEL[category]} | {count} |")
    lines.append(f"| Crypto libraries that need action | {len(action)} of {len(libraries)} |")
    runtimes = runtimes or []
    old = [r for r in runtimes if r.needs_action]
    if runtimes:
        lines.append(f"| Runtimes that need an upgrade | {len(old)} of {len(runtimes)} |")
    keys = keys or []
    leaks = [k for k in keys if k.leak]
    if keys:
        lines.append(f"| Keys and certificates in the repository | {len(keys)} ({len(leaks)} private) |")
    if not findings and not action and not leaks and not old:
        lines += ["", "Nothing needs action."]
    for category in URGENCY:
        items = [f for f in findings if f.rule.category == category]
        if items:
            lines += ["", f"## {URGENCY_LABEL[category]}", ""]
            for f in items:
                where = f"`{f.path}:{f.line}`"
                lines.append(
                    f"- **{f.rule.title}** ({f.rule.algorithm}, {f.rule.severity}, {agility.label(f)}) at {where}  "
                )
                lines.append(f"  Fix: {f.rule.fix}")
                for d in upcoming_for_algorithm(f.rule.algorithm, now.date()):
                    verified = f"verified on {d.last_verified.isoformat()}"
                    lines.append(f"  Deadline: {d.date.isoformat()} ({d.status}, {verified}), {d.title}.")
    if findings:
        lines += [
            "",
            "## Crypto agility",
            "",
            "How hard it would be to swap the algorithms above, from the findings only; no combined score.",
            "",
            "| Indicator | Value | What it means | Next step |",
            "| --- | --- | --- | --- |",
        ]
        lines += [f"| {i.name} | {i.value} | {i.meaning} | {i.next_step} |" for i in agility.indicators(findings)]
    if libraries:
        lines += [
            "",
            "## Crypto libraries",
            "",
            f"Catalogue reviewed {reviewed().isoformat()}; check the release notes before relying on a status.",
            "",
            "| Library | Version | Status | Where | Note | Action | Source |",
            "| --- | --- | --- | --- | --- | --- | --- |",
        ]
        for lib in libraries:
            cells = [lib.name, lib.version, lib.status, lib.file, lib.note, lib.action, _link(lib.source)]
            lines.append("| " + " | ".join(cells) + " |")
    if runtimes:
        lines += [
            "",
            "## Runtimes",
            "",
            "| Runtime | Version | Where | Status | Action | Source |",
            "| --- | --- | --- | --- | --- | --- |",
        ]
        lines += [
            f"| {r.label} | {r.version} | {r.file} | {r.status} | {r.action} | {_link(r.source)} |" for r in runtimes
        ]
    if keys:
        lines += [
            "",
            "## Keys and certificates",
            "",
            "Stored in the repository; only their type is shown, never their content.",
            "",
            "| Where | Kind | Key | Expires | Deadlines |",
            "| --- | --- | --- | --- | --- |",
        ]
        for k in keys:
            kind = f"**{k.kind}: remove and rotate**" if k.leak else k.kind
            subject = f" ({k.subject})" if k.subject else ""
            expires = k.expires.isoformat() if k.expires else ""
            dates = ", ".join(d.date.isoformat() for d in upcoming_for_key(k.algorithm, k.detail, now.date()))
            lines.append(f"| `{k.path}`{subject} | {kind} | {k.key} | {expires} | {dates} |")
        if leaks:
            lines += ["", f"Private keys: {LEAK_FIX}"]
    return "\n".join(lines) + "\n"
