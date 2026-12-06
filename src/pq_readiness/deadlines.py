"""Deadlines: what is fine today but stops being acceptable on a known date."""

from __future__ import annotations

import datetime as dt
from dataclasses import dataclass
from importlib import resources
from typing import Any

import yaml

from .certs import CertificateInfo


@dataclass(frozen=True)
class Deadline:
    id: str
    title: str
    date: dt.date
    status: str
    fix: str
    source: str
    certificates: dict[str, Any]
    algorithms: tuple[str, ...]

    def matches_certificate(self, cert: CertificateInfo) -> bool:
        rule = self.certificates
        if not rule or (rule.get("role") == "ca" and not cert.is_ca):
            return False
        details = rule.get("key_details")
        return cert.key_type in rule.get("key_types", []) and (not details or cert.key_detail in details)

    def matches_key(self, key_type: str, key_detail: str) -> bool:
        """A key found outside a chain: only rules that apply to any certificate key, not only to CA keys."""
        rule = self.certificates
        if not rule or rule.get("role") == "ca":
            return False
        details = rule.get("key_details")
        return key_type in rule.get("key_types", []) and (not details or key_detail in details)

    def matches_algorithm(self, algorithm: str) -> bool:
        return algorithm in self.algorithms

    def days_left(self, today: dt.date) -> int:
        return (self.date - today).days


def load() -> list[Deadline]:
    raw = yaml.safe_load(resources.files("pq_readiness").joinpath("deadlines.yaml").read_text())
    deadlines = []
    for item in raw:
        applies = item.get("applies_to") or {}
        if not isinstance(item.get("date"), dt.date) or item.get("status") not in ("final", "announced", "draft"):
            raise ValueError(f"deadline {item.get('id')!r}: needs a date and a status (final, announced or draft)")
        deadlines.append(
            Deadline(
                id=item["id"],
                title=item["title"],
                date=item["date"],
                status=item["status"],
                fix=" ".join(str(item["fix"]).split()),
                source=item["source"],
                certificates=applies.get("certificates") or {},
                algorithms=tuple(applies.get("algorithms") or ()),
            )
        )
    return sorted(deadlines, key=lambda d: d.date)


def upcoming_for_certificates(certs: list[CertificateInfo], today: dt.date) -> list[tuple[Deadline, CertificateInfo]]:
    """Each future deadline with the first certificate of the chain it applies to."""
    found = []
    for deadline in load():
        if deadline.date < today:
            continue
        hit = next((c for c in certs if deadline.matches_certificate(c)), None)
        if hit:
            found.append((deadline, hit))
    return found


def upcoming_for_key(key_type: str, key_detail: str, today: dt.date) -> list[Deadline]:
    return [d for d in load() if d.date >= today and d.matches_key(key_type, key_detail)]


def upcoming_for_algorithm(algorithm: str, today: dt.date) -> list[Deadline]:
    return [d for d in load() if d.date >= today and d.matches_algorithm(algorithm)]
