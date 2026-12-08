"""CycloneDX 1.6 CBOM (cryptography bill of materials) from repo and domain results."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime
from typing import Any

from . import __version__, agility
from .keys import CERTIFICATE, KeyItem
from .libraries import Library
from .report import Assessment
from .scanner import Finding

_PRIMITIVE = {"key-exchange": "key-agree", "signature": "signature", "key": "pke", "certificate": "signature"}


def _algorithms(findings: list[Finding]) -> list[dict[str, Any]]:
    grouped: dict[tuple[str, str], list[Finding]] = {}
    for f in findings:
        grouped.setdefault((f.rule.algorithm, f.rule.category), []).append(f)
    components = []
    for (algorithm, category), items in sorted(grouped.items()):
        if category == "protocol":
            props: dict[str, Any] = {"assetType": "protocol", "protocolProperties": {"type": "tls"}}
        else:
            props = {
                "assetType": "algorithm",
                "algorithmProperties": {"primitive": _PRIMITIVE.get(category, "other"), "nistQuantumSecurityLevel": 0},
            }
        components.append(
            {
                "type": "cryptographic-asset",
                "bom-ref": f"crypto/{category}/{algorithm}",
                "name": algorithm,
                "cryptoProperties": props,
                "evidence": {"occurrences": [{"location": f.path, "line": f.line} for f in items]},
            }
        )
    return components


def _library(lib: Library) -> dict[str, Any]:
    purl_type = {
        "pypi": "pypi",
        "npm": "npm",
        "maven": "maven",
        "nuget": "nuget",
        "golang": "golang",
        "cargo": "cargo",
        "packagist": "composer",
        "rubygems": "gem",
    }[lib.ecosystem]
    name = lib.name.replace(":", "/") if lib.ecosystem == "maven" else lib.name
    if lib.ecosystem == "npm" and name.startswith("@"):
        name = "%40" + name[1:]  # purl encodes the scope's @
    return {
        "type": "library",
        "bom-ref": f"lib/{lib.ecosystem}/{lib.name}@{lib.version}",
        "name": lib.name,
        "version": lib.version,
        "purl": f"pkg:{purl_type}/{name}@{lib.version}",
        "properties": [
            {"name": "pq-readiness:status", "value": lib.status},
            {"name": "pq-readiness:note", "value": lib.note},
        ],
    }


def _key(index: int, k: KeyItem) -> dict[str, Any]:
    """A stored key or certificate as a CBOM asset: metadata only, never key material."""
    evidence = {"occurrences": [{"location": k.path}]}
    properties = [
        {"name": "pq-readiness:key", "value": k.key},
        {"name": "pq-readiness:readable", "value": str(k.readable).lower()},
    ]
    if k.kind == CERTIFICATE:
        crypto: dict[str, Any] = {
            "assetType": "certificate",
            "certificateProperties": {"subjectName": k.subject, "certificateFormat": "X.509"},
        }
        if k.expires:
            crypto["certificateProperties"]["notValidAfter"] = f"{k.expires.isoformat()}T00:00:00Z"
    else:
        material: dict[str, Any] = {"type": k.kind.replace(" ", "-")}
        if size := next((int(word) for word in k.detail.split() if word.isdigit()), None):
            material["size"] = size
        crypto = {"assetType": "related-crypto-material", "relatedCryptoMaterialProperties": material}
    return {
        "type": "cryptographic-asset",
        "bom-ref": f"key/{k.path}/{index}",
        "name": f"{k.kind} {k.key}".strip(),
        "cryptoProperties": crypto,
        "evidence": evidence,
        "properties": properties,
    }


def _domain(a: Assessment) -> list[dict[str, Any]]:
    if not a.probe:
        return []
    p = a.probe
    items: list[dict[str, Any]] = [
        {
            "type": "cryptographic-asset",
            "bom-ref": f"tls/{a.target}",
            "name": f"TLS {a.target}",
            "cryptoProperties": {
                "assetType": "protocol",
                "protocolProperties": {"type": "tls", "version": (p.tls_version or "").removeprefix("TLSv")},
            },
            "properties": [
                {"name": "pq-readiness:key-exchange-group", "value": p.group or "unknown"},
                {"name": "pq-readiness:verdict", "value": a.verdict.label},
            ],
        }
    ]
    for i, c in enumerate(a.certificates):
        items.append(
            {
                "type": "cryptographic-asset",
                "bom-ref": f"cert/{a.target}/{i}",
                "name": c.subject,
                "cryptoProperties": {
                    "assetType": "certificate",
                    "certificateProperties": {
                        "subjectName": c.subject,
                        "issuerName": c.issuer,
                        "notValidAfter": c.not_after.isoformat(),
                        "certificateFormat": "X.509",
                    },
                },
                "properties": [{"name": "pq-readiness:key", "value": f"{c.key_type} {c.key_detail}".strip()}],
            }
        )
    return items


def build_cbom(
    findings: list[Finding] | None = None,
    libraries: list[Library] | None = None,
    assessments: list[Assessment] | None = None,
    keys: list[KeyItem] | None = None,
) -> dict[str, Any]:
    components = _algorithms(findings or []) + [_library(lib) for lib in libraries or []]
    components += [_key(i, k) for i, k in enumerate(keys or [])]
    for a in assessments or []:
        components += _domain(a)
    metadata: dict[str, Any] = {
        "timestamp": datetime.now(UTC).isoformat(timespec="seconds"),
        "tools": {"components": [{"type": "application", "name": "pq-readiness", "version": __version__}]},
    }
    if findings:
        metadata["properties"] = [
            {"name": f"pq-readiness:agility:{i.key}", "value": i.value} for i in agility.indicators(findings)
        ]
    return {
        "bomFormat": "CycloneDX",
        "specVersion": "1.6",
        "serialNumber": f"urn:uuid:{uuid.uuid4()}",
        "version": 1,
        "metadata": metadata,
        "components": components,
    }
