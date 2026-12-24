"""Probe a server's TLS handshake: protocol version and the negotiated key-exchange group.

The key exchange is what "harvest now, decrypt later" attacks target, so the first question for any domain is
whether it negotiates a post-quantum (usually hybrid) group such as X25519MLKEM768.

Two ways to probe, in this order:
1. Python's own ssl module (Python 3.15+ with OpenSSL 3.5+): `SSLContext.set_groups` / `SSLSocket.group()`.
2. `openssl s_client -groups …` (OpenSSL 3.5+), for older Python builds.
"""

from __future__ import annotations

import re
import shutil
import socket
import ssl
import subprocess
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
    chain: tuple[bytes, ...] = ()  # DER certificates as presented by the server, leaf first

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


def python_supports_groups() -> bool:
    return hasattr(ssl.SSLContext, "set_groups") and hasattr(ssl.SSLSocket, "group")


def _context(verify: bool) -> ssl.SSLContext:
    context = ssl.create_default_context()
    if not verify:
        context.check_hostname = False
        context.verify_mode = ssl.CERT_NONE
    supported = set(context.get_groups())
    offered = [g for g in PREFERRED_GROUPS if g in supported]
    if offered:
        context.set_groups(":".join(offered))
    return context


def _probe_python(host: str, port: int, timeout: float) -> ProbeResult:
    verified = True
    for verify in (True, False):
        try:
            with (
                socket.create_connection((host, port), timeout=timeout) as raw,
                _context(verify).wrap_socket(raw, server_hostname=host) as tls,
            ):
                cipher = tls.cipher()
                chain = tuple(bytes(cert) for cert in tls.get_unverified_chain())
                return ProbeResult(
                    host, port, tls.version(), tls.group(), cipher[0] if cipher else None, verified, "python", chain
                )
        except ssl.SSLCertVerificationError:
            verified = False  # probe the key exchange anyway; the certificate check reports the problem
        except TimeoutError as error:
            raise ProbeError(f"{host}:{port} did not answer within {timeout:g} s") from error
        except socket.gaierror as error:
            raise ProbeError(f"{host} could not be resolved") from error
        except UnicodeError as error:
            raise ProbeError(f"Not a valid host: {host!r}") from error
        except (ssl.SSLError, OSError) as error:
            raise ProbeError(f"TLS handshake with {host}:{port} failed: {error}") from error
    raise ProbeError(f"TLS handshake with {host}:{port} failed")


_OPENSSL_VERSION = re.compile(r"OpenSSL (\d+)\.(\d+)")


def find_openssl() -> str | None:
    """An `openssl` binary with ML-KEM support (OpenSSL 3.5 or newer), if one is installed."""
    candidates = [
        shutil.which("openssl"),
        "/opt/homebrew/opt/openssl@3/bin/openssl",
        "/usr/local/opt/openssl@3/bin/openssl",
    ]
    for path in filter(None, candidates):
        try:
            out = subprocess.run([path, "version"], capture_output=True, text=True, timeout=5).stdout
        except OSError:
            continue
        match = _OPENSSL_VERSION.search(out)
        if match and (int(match[1]), int(match[2])) >= (3, 5):
            return path
    return None


def parse_s_client(output: str) -> tuple[str | None, str | None, str | None]:
    """(tls version, negotiated group, cipher) from `openssl s_client` output."""

    def field(pattern: str) -> str | None:
        match = re.search(pattern, output, re.M)
        return match[1].strip() if match else None

    version = field(r"^\s*Protocol\s*:\s*(\S+)") or field(r"^New, (TLSv[\d.]+),")
    group = field(r"^Negotiated TLS1\.3 group:\s*(\S+)") or field(r"^(?:Server|Peer) Temp Key:\s*([^,\s]+)")
    cipher = field(r"^\s*Cipher\s*:\s*(\S+)") or field(r"^New, TLSv[\d.]+, Cipher is (\S+)")
    return version, group, cipher


_PEM = re.compile(r"-----BEGIN CERTIFICATE-----.+?-----END CERTIFICATE-----", re.S)


def parse_pem_chain(output: str) -> tuple[bytes, ...]:
    """DER certificates from the PEM blocks that `openssl s_client -showcerts` prints, in order."""
    return tuple(ssl.PEM_cert_to_DER_cert(block) for block in _PEM.findall(output))


def _probe_openssl(openssl: str, host: str, port: int, timeout: float) -> ProbeResult:
    command = [
        openssl,
        "s_client",
        "-connect",
        f"{host}:{port}",
        "-servername",
        host,
        "-groups",
        ":".join(PREFERRED_GROUPS[:8]),
        "-showcerts",
    ]
    try:
        done = subprocess.run(command, input="", capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired as error:
        raise ProbeError(f"{host}:{port} did not answer within {timeout:g} s") from error
    version, group, cipher = parse_s_client(done.stdout)
    if not version or version == "(NONE)":
        detail = (done.stderr.strip().splitlines() or ["no handshake"])[-1]
        raise ProbeError(f"TLS handshake with {host}:{port} failed: {detail}")
    verified = re.search(r"Verify return code: 0 \(ok\)", done.stdout) is not None
    return ProbeResult(host, port, version, group, cipher, verified, "openssl", parse_pem_chain(done.stdout))


def probe(target: str, timeout: float = 10.0) -> ProbeResult:
    """Connect once and report the negotiated TLS version and key-exchange group."""
    host, port = parse_target(target)
    if python_supports_groups():
        return _probe_python(host, port, timeout)
    openssl = find_openssl()
    if openssl:
        return _probe_openssl(openssl, host, port, timeout)
    raise ProbeError(
        "This Python cannot report the key-exchange group and no OpenSSL 3.5+ was found. "
        "Use Python 3.15 or install OpenSSL 3.5 or newer."
    )
