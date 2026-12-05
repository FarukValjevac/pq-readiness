"""Probe a server's TLS handshake: protocol version and the negotiated key-exchange group.

The key exchange is what "harvest now, decrypt later" attacks target, so the first question for any domain is
whether it negotiates a post-quantum (usually hybrid) group such as X25519MLKEM768.

Two ways to probe, in this order:
1. Python's own ssl module (Python 3.15+ with OpenSSL 3.5+): `SSLContext.set_groups` / `SSLSocket.group()`.
2. `openssl s_client -groups …` (OpenSSL 3.5+), for older Python builds.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from enum import StrEnum

# Groups offered to the server, best first. The server picks; offering post-quantum groups first means a server
# that supports them will use them.
PREFERRED_GROUPS = (
    "X25519MLKEM768",
    "SecP256r1MLKEM768",
    "SecP384r1MLKEM1024",
    "MLKEM768",
    "MLKEM1024",
    "x25519",
    "secp256r1",
    "secp384r1",
    "x448",
    "secp521r1",
)

DEFAULT_PORT = 443


class GroupKind(StrEnum):
    HYBRID_PQ = "hybrid post-quantum"
    PQ = "post-quantum only"
    PRE_STANDARD_PQ = "pre-standard post-quantum"
    CLASSICAL = "classical"
    UNKNOWN = "unknown"


_HYBRID = {"x25519mlkem768", "secp256r1mlkem768", "secp384r1mlkem1024", "curvesm2mlkem768"}
_PQ_ONLY = {"mlkem512", "mlkem768", "mlkem1024"}
_PRE_STANDARD = {"x25519kyber768draft00", "x25519kyber512draft00", "secp256r1kyber768draft00"}
_CLASSICAL = {
    "x25519",
    "x448",
    "secp256r1",
    "secp384r1",
    "secp521r1",
    "prime256v1",
    "p-256",
    "p-384",
    "p-521",
    "ffdhe2048",
    "ffdhe3072",
    "ffdhe4096",
    "ffdhe6144",
    "ffdhe8192",
}


def classify_group(name: str | None) -> GroupKind:
    """What kind of key exchange a negotiated group name stands for."""
    if not name:
        return GroupKind.UNKNOWN
    key = name.strip().lower()
    if key in _HYBRID:
        return GroupKind.HYBRID_PQ
    if key in _PQ_ONLY:
        return GroupKind.PQ
    if key in _PRE_STANDARD:
        return GroupKind.PRE_STANDARD_PQ
    if key in _CLASSICAL or key.startswith(("brainpool", "secp", "ffdhe")):
        return GroupKind.CLASSICAL
    return GroupKind.UNKNOWN


@dataclass(frozen=True)
class ProbeResult:
    host: str
    port: int
    tls_version: str | None
    group: str | None
    cipher: str | None
    certificate_verified: bool
    method: str  # "python" or "openssl"

    @property
    def group_kind(self) -> GroupKind:
        return classify_group(self.group)

    @property
    def post_quantum(self) -> bool:
        return self.group_kind in (GroupKind.HYBRID_PQ, GroupKind.PQ)


class ProbeError(Exception):
    """The host could not be probed; the message is meant for the user."""


def parse_target(target: str) -> tuple[str, int]:
    """`example.com`, `example.com:8443` or `https://example.com/path` → (host, port)."""
    value = re.sub(r"^[a-z]+://", "", target.strip(), flags=re.I).split("/", 1)[0]
    if value.startswith("["):  # [IPv6]:port
        host, _, rest = value[1:].partition("]")
        port = rest.removeprefix(":")
    else:
        host, sep, port = value.rpartition(":") if value.count(":") == 1 else (value, "", "")
        if not sep:
            host, port = value, ""
    if not host:
        raise ProbeError(f"Not a valid host: {target!r}")
    if port and not port.isdigit():
        raise ProbeError(f"Not a valid port in {target!r}")
    return host, int(port) if port else DEFAULT_PORT
