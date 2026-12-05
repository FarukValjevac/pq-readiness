"""Turn probe and certificate results into a verdict per domain, and render reports."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import IntEnum

from .certs import CertificateInfo, analyse_chain
from .libraries import Library
from .scanner import URGENCY, URGENCY_LABEL, Finding
from .tls import GroupKind, ProbeResult


class Verdict(IntEnum):
    """Ordered from best to worst, so `max()` gives the worst verdict."""

    READY = 0
    PARTLY_READY = 1
    NOT_READY = 2
    ERROR = 3

    @property
    def label(self) -> str:
        return {0: "ready", 1: "partly ready", 2: "not ready", 3: "error"}[self.value]


@dataclass(frozen=True)
class Assessment:
    target: str
    verdict: Verdict
    reasons: list[str]
    probe: ProbeResult | None = None
    certificates: list[CertificateInfo] = field(default_factory=list)


def assess(result: ProbeResult) -> Assessment:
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
    return Assessment(f"{result.host}:{result.port}", verdict, reasons, result, certificates)


def failed(target: str, error: str) -> Assessment:
    return Assessment(target, Verdict.ERROR, [error])


def worst(assessments: list[Assessment]) -> Verdict:
    return max((a.verdict for a in assessments), default=Verdict.READY)


def _certificate_line(cert: CertificateInfo, index: int, now: datetime) -> str:
    role = "leaf" if index == 0 else ("CA" if cert.is_ca else "chain")
    vulnerable = "  quantum-vulnerable" if cert.quantum_vulnerable else ""
    expiry = f"expires {cert.not_after:%Y-%m-%d} ({cert.days_left(now)} days)"
    return (
        f"{role:5}  {cert.subject}  {cert.key_type} {cert.key_detail}  {cert.signature_algorithm}  {expiry}{vulnerable}"
    )


def render_terminal(assessments: list[Assessment], now: datetime | None = None) -> str:
    now = now or datetime.now(UTC)
    lines: list[str] = []
    for a in assessments:
        lines.append(f"{a.target}  {a.verdict.label.upper()}")
        if a.probe:
            p = a.probe
            lines.append(f"  TLS     {p.tls_version}  {p.group or '?'}  ({p.group_kind})  via {p.method}")
        lines += [f"  cert   {_certificate_line(c, i, now)}" for i, c in enumerate(a.certificates)]
        lines += [f"  - {reason}" for reason in a.reasons]
        lines.append("")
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
        lines.append(f"| {a.target} | **{a.verdict.label}** | {tls_version} | {group} |")
    for a in assessments:
        lines += ["", f"## {a.target}: {a.verdict.label}", ""]
        lines += [f"- {reason}" for reason in a.reasons]
        if a.certificates:
            lines += ["", "| Certificate | Role | Key | Signature | Expires |", "| --- | --- | --- | --- | --- |"]
            for i, c in enumerate(a.certificates):
                role = "leaf" if i == 0 else ("CA" if c.is_ca else "chain")
                key = f"{c.key_type} {c.key_detail}".strip()
                lines.append(f"| {c.subject} | {role} | {key} | {c.signature_algorithm} | {c.not_after:%Y-%m-%d} |")
    return "\n".join(lines) + "\n"


def render_repo_markdown(
    folder: str, findings: list[Finding], libraries: list[Library], now: datetime | None = None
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
    if not findings and not action:
        lines += ["", "Nothing needs action."]
    for category in URGENCY:
        items = [f for f in findings if f.rule.category == category]
        if items:
            lines += ["", f"## {URGENCY_LABEL[category]}", ""]
            for f in items:
                lines.append(f"- **{f.rule.title}** ({f.rule.algorithm}, {f.rule.severity}) at `{f.path}:{f.line}`  ")
                lines.append(f"  Fix: {f.rule.fix}")
    if libraries:
        lines += [
            "",
            "## Crypto libraries",
            "",
            "| Library | Version | Status | Where | Note |",
            "| --- | --- | --- | --- | --- |",
        ]
        lines += [f"| {lib.name} | {lib.version} | {lib.status} | {lib.file} | {lib.note} |" for lib in libraries]
    return "\n".join(lines) + "\n"
