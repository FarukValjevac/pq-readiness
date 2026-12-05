from datetime import UTC, datetime, timedelta

import pytest
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec, ed25519, rsa
from cryptography.x509.oid import NameOID

from pq_readiness.certs import analyse, analyse_chain

NOW = datetime(2026, 12, 5, tzinfo=UTC)

type PrivateKey = rsa.RSAPrivateKey | ec.EllipticCurvePrivateKey | ed25519.Ed25519PrivateKey


def make_cert(key: PrivateKey, name: str, ca: bool = False, days: int = 90) -> bytes:
    subject = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, name)])
    builder = (
        x509.CertificateBuilder()
        .subject_name(subject)
        .issuer_name(subject)
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(NOW - timedelta(days=1))
        .not_valid_after(NOW + timedelta(days=days))
        .add_extension(x509.BasicConstraints(ca=ca, path_length=None), critical=True)
    )
    algorithm = None if isinstance(key, ed25519.Ed25519PrivateKey) else hashes.SHA256()
    return builder.sign(key, algorithm).public_bytes(serialization.Encoding.DER)


@pytest.mark.parametrize(
    ("key", "key_type", "detail", "signature"),
    [
        (rsa.generate_private_key(public_exponent=65537, key_size=2048), "RSA", "2048 bits", "sha256WithRSAEncryption"),
        (ec.generate_private_key(ec.SECP256R1()), "ECDSA", "P-256", "ecdsa-with-SHA256"),
        (ec.generate_private_key(ec.SECP384R1()), "ECDSA", "P-384", "ecdsa-with-SHA256"),
        (ed25519.Ed25519PrivateKey.generate(), "Ed25519", "255 bits", "ed25519"),
    ],
)
def test_key_types(key: PrivateKey, key_type: str, detail: str, signature: str) -> None:
    info = analyse(make_cert(key, "example.com"))
    assert (info.key_type, info.key_detail, info.signature_algorithm) == (key_type, detail, signature)
    assert info.subject == "example.com" and info.quantum_vulnerable


def test_expiry_and_ca_flag() -> None:
    info = analyse(make_cert(ec.generate_private_key(ec.SECP256R1()), "Root", ca=True, days=30))
    assert info.is_ca
    assert info.days_left(NOW) == 30


def test_chain_keeps_server_order() -> None:
    leaf = make_cert(ec.generate_private_key(ec.SECP256R1()), "leaf")
    root = make_cert(rsa.generate_private_key(public_exponent=65537, key_size=2048), "root", ca=True)
    assert [c.subject for c in analyse_chain([leaf, root])] == ["leaf", "root"]
