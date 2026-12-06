"""Crypto agility: how hard it would be to swap the algorithm behind a finding.

A finding is
- **configurable** when the algorithm comes from configuration (environment, settings, config objects, injected
  values) or the finding is itself in a configuration file: changing it needs no code change;
- **hard-coded** when the line names the algorithm in a literal or in the API it calls: changing it needs a code change;
- **unknown** when the line shows neither. Nothing is guessed.
"""

from __future__ import annotations

import re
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
