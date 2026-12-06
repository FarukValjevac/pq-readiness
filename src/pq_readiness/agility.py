"""Crypto agility: how hard it would be to swap the algorithm behind a finding.

A finding is
- **configurable** when the algorithm comes from configuration (environment, settings, config objects, injected
  values) or the finding is itself in a configuration file: changing it needs no code change;
- **hard-coded** when the line names the algorithm in a literal or in the API it calls: changing it needs a code change;
- **unknown** when the line shows neither. Nothing is guessed.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import PurePosixPath

from .scanner import Finding

HARD_CODED = "hard-coded"
CONFIGURABLE = "configurable"
UNKNOWN = "unknown"

_CODE = {".py", ".js", ".mjs", ".cjs", ".ts", ".tsx", ".java", ".kt", ".cs", ".go", ".rb", ".php", ".rs"}
_SCRIPTS = {".sh", ".bash", ".zsh", ".ps1", ".cmd", ".bat"}

# Values read from configuration: environment, settings objects, injected properties, templating.
_CONFIG_SOURCE = re.compile(
    r"os\.environ|os\.getenv|getenv\(|process\.env|Environment\.GetEnvironmentVariable|System\.getenv"
    r"|\bsettings\.|\bconfig(?:uration)?\s*[.\[(]|\bConfiguration\[|\bcfg\.|\bconf\.|@Value\(|viper\.Get"
    r"|\$\{[\w.:-]+\}|\{\{\s*[\w.]+\s*\}\}|\bget(?:_|)(?:setting|config)\w*\(",
    re.I,
)
# An algorithm named in a string literal …
_LITERAL = re.compile(
    r"""["'`](?:RS|PS|ES)(?:256|384|512)["'`]|["'`](?:RSA|EC|ECDSA|ECDH|DH|DSA|X25519|XDH|ed25519|ec|rsa)["'`]"""
    r"""|["'`](?:prime256v1|secp\d+r1|P-?(?:256|384|521)|X25519)["'`]|namedCurve\s*:\s*["'`]""",
    re.I,
)
# … or in the API the line calls.
_API = re.compile(
    r"\b(?:rsa|ec|ecdsa|ecdh|x25519)\.\w+\(|\bRSA\.\w+\(|\bRSACryptoServiceProvider\b|\bECDsa\.\w+\(|\bECDiffieHellman\.\w+\("
    r"|\bX25519PrivateKey\.\w+\(|\bSECP\d+R1\(|ecdh\.(?:P256|P384|P521|X25519)\(\)|createECDH\(|createDiffieHellman\(",
)


def classify(finding: Finding) -> str:
    """configurable, hard-coded or unknown, from the finding's file and line only."""
    if PurePosixPath(finding.path).suffix.lower() not in _CODE | _SCRIPTS:
        return CONFIGURABLE  # a setting in a configuration or build file
    line = finding.snippet
    if _CONFIG_SOURCE.search(line):
        return CONFIGURABLE
    if _LITERAL.search(line) or _API.search(line):
        return HARD_CODED
    return UNKNOWN


def label(finding: Finding) -> str:
    """For reports: 'hard-coded', 'configurable' or 'source unknown'."""
    kind = classify(finding)
    return "source unknown" if kind == UNKNOWN else kind


@dataclass(frozen=True)
class Indicator:
    key: str  # stable id for the CBOM property
    name: str
    value: str
    meaning: str
    next_step: str


_CLASSICAL_LISTS = {"tls-classical-groups", "ssh-kex-classical"}
_NOT_FIRST = {"tls-hybrid-not-first", "ssh-kex-hybrid-not-first"}
_NO_FALLBACK = {"tls-pq-no-fallback", "ssh-kex-no-fallback"}


def indicators(findings: list[Finding]) -> list[Indicator]:
    """Transparent indicators computed from the findings only; deliberately no combined score."""
    kinds = [classify(f) for f in findings]
    hard, configurable, unknown = (kinds.count(k) for k in (HARD_CODED, CONFIGURABLE, UNKNOWN))
    known = hard + configurable
    share = f"{round(100 * hard / known)} %" if known else "n/a"
    files = {f.path for f in findings}
    algorithms = sorted({f.rule.algorithm for f in findings})
    rules = [f.rule.id for f in findings]
    classical = sum(r in _CLASSICAL_LISTS for r in rules)
    not_first = sum(r in _NOT_FIRST for r in rules)
    no_fallback = sum(r in _NO_FALLBACK for r in rules)
    return [
        Indicator(
            "hard-coded-share",
            "Hard-coded uses",
            f"{share} ({hard} hard-coded, {configurable} configurable, {unknown} source unknown)",
            "How many uses need a code change to swap the algorithm.",
            "Read algorithm choices from configuration so the next change is a setting, not a release."
            if hard
            else "Keep algorithm choices in configuration.",
        ),
        Indicator(
            "spread",
            "Spread",
            f"{len(files)} file(s), {len(algorithms)} algorithm(s){': ' + ', '.join(algorithms) if algorithms else ''}",
            "How many places a swap touches.",
            "Route cryptography through one module or library so a swap happens in one place."
            if len(files) > 1
            else "Keep cryptography in one place.",
        ),
        Indicator(
            "key-exchange-settings",
            "Key-exchange settings",
            f"{classical} classical only, {not_first} hybrid not first, {no_fallback} without fallback",
            "Whether TLS and SSH settings offer a hybrid post-quantum exchange first and keep a classical fallback.",
            "Offer X25519MLKEM768 (SSH: mlkem768x25519-sha256) first and keep X25519 as fallback."
            if classical or not_first or no_fallback
            else "No key-exchange settings to change were found.",
        ),
    ]
