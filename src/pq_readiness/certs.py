"""Analyse X.509 certificates: what each certificate's key and signature depend on.

Every public-key algorithm in today's web PKI (RSA, ECDSA on P-256/P-384/P-521, Ed25519/Ed448) can be broken by a
large enough quantum computer. Certificates matter less urgently than the key exchange (a forged certificate only
helps an attacker live, not retroactively), but long-lived CA keys need to move first.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime

from cryptography import x509
from cryptography.hazmat.primitives.asymmetric import dsa, ec, ed448, ed25519, rsa, x448, x25519
from cryptography.x509.oid import NameOID

QUANTUM_VULNERABLE = frozenset({"RSA", "ECDSA", "Ed25519", "Ed448", "X25519", "X448", "DSA"})


@dataclass(frozen=True)
class CertificateInfo:
    subject: str
    issuer: str
    key_type: str  # "RSA", "ECDSA", "Ed25519", "Ed448", "DSA", or the class name for anything else
    key_detail: str  # "2048 bits", "P-256", …
    signature_algorithm: str
    not_after: datetime
    is_ca: bool

    @property
    def quantum_vulnerable(self) -> bool:
        return self.key_type in QUANTUM_VULNERABLE

    def days_left(self, now: datetime | None = None) -> int:
        return (self.not_after - (now or datetime.now(UTC))).days


_CURVES = {"secp256r1": "P-256", "secp384r1": "P-384", "secp521r1": "P-521"}


def display_name(name: x509.Name) -> str:
    """Common name, else organisation, else the full distinguished name."""
    common = name.get_attributes_for_oid(NameOID.COMMON_NAME)
    if common:
        return str(common[0].value)
    organisation = name.get_attributes_for_oid(NameOID.ORGANIZATION_NAME)
    return str(organisation[0].value) if organisation else name.rfc4514_string()


def describe_key(key: object) -> tuple[str, str]:
    """(key type, size or curve) of a public or private key object, e.g. ("ECDSA", "P-256")."""
    if isinstance(key, rsa.RSAPublicKey | rsa.RSAPrivateKey):
        return "RSA", f"{key.key_size} bits"
    if isinstance(key, ec.EllipticCurvePublicKey | ec.EllipticCurvePrivateKey):
        return "ECDSA", _CURVES.get(key.curve.name, key.curve.name)
    if isinstance(key, ed25519.Ed25519PublicKey | ed25519.Ed25519PrivateKey):
        return "Ed25519", "255 bits"
    if isinstance(key, ed448.Ed448PublicKey | ed448.Ed448PrivateKey):
        return "Ed448", "448 bits"
    if isinstance(key, x25519.X25519PublicKey | x25519.X25519PrivateKey):
        return "X25519", "255 bits"
    if isinstance(key, x448.X448PublicKey | x448.X448PrivateKey):
        return "X448", "448 bits"
    if isinstance(key, dsa.DSAPublicKey | dsa.DSAPrivateKey):
        return "DSA", f"{key.key_size} bits"
    return type(key).__name__.removesuffix("PublicKey").removesuffix("PrivateKey").lstrip("_"), ""


def _signature(cert: x509.Certificate) -> str:
    oid = cert.signature_algorithm_oid
    return oid._name if oid._name != "Unknown OID" else oid.dotted_string


def _is_ca(cert: x509.Certificate) -> bool:
    try:
        return bool(cert.extensions.get_extension_for_class(x509.BasicConstraints).value.ca)
    except x509.ExtensionNotFound:
        return False


def analyse(der: bytes) -> CertificateInfo:
    cert = x509.load_der_x509_certificate(der)
    key_type, key_detail = describe_key(cert.public_key())
    return CertificateInfo(
        subject=display_name(cert.subject),
        issuer=display_name(cert.issuer),
        key_type=key_type,
        key_detail=key_detail,
        signature_algorithm=_signature(cert),
        not_after=cert.not_valid_after_utc,
        is_ca=_is_ca(cert),
    )


def analyse_chain(chain: tuple[bytes, ...] | list[bytes]) -> list[CertificateInfo]:
    """Analyse a chain as presented by the server, leaf first."""
    return [analyse(der) for der in chain]
