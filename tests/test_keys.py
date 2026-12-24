import base64
import json
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec, ed25519, rsa
from cryptography.x509.oid import NameOID

from pq_readiness.keys import CERTIFICATE, PRIVATE, PUBLIC, find_keys

type PrivateKey = rsa.RSAPrivateKey | ec.EllipticCurvePrivateKey | ed25519.Ed25519PrivateKey

RSA_2048 = rsa.generate_private_key(public_exponent=65537, key_size=2048)
RSA_4096 = rsa.generate_private_key(public_exponent=65537, key_size=4096)
P256 = ec.generate_private_key(ec.SECP256R1())
P384 = ec.generate_private_key(ec.SECP384R1())
ED25519 = ed25519.Ed25519PrivateKey.generate()
PEM, DER, OPENSSH = serialization.Encoding.PEM, serialization.Encoding.DER, serialization.Encoding.OpenSSH
PKCS8, SPKI = serialization.PrivateFormat.PKCS8, serialization.PublicFormat.SubjectPublicKeyInfo
NONE = serialization.NoEncryption()


def certificate(key: PrivateKey, name: str = "app.example") -> x509.Certificate:
    subject = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, name)])
    now = datetime.now(UTC)
    return (
        x509.CertificateBuilder()
        .subject_name(subject)
        .issuer_name(subject)
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(now - timedelta(days=1))
        .not_valid_after(datetime(2027, 3, 1, tzinfo=UTC))
        .sign(key, None if isinstance(key, ed25519.Ed25519PrivateKey) else hashes.SHA256())
    )


def b64(number: int, length: int) -> str:
    return base64.urlsafe_b64encode(number.to_bytes(length, "big")).rstrip(b"=").decode()


def one(root: Path) -> tuple[str, str, str]:
    [item] = find_keys(root)
    return item.kind, item.algorithm, item.detail


@pytest.mark.parametrize(
    ("key", "algorithm", "detail"),
    [
        (RSA_2048, "RSA", "2048 bits"),
        (RSA_4096, "RSA", "4096 bits"),
        (P256, "ECDSA", "P-256"),
        (P384, "ECDSA", "P-384"),
        (ED25519, "Ed25519", "255 bits"),
    ],
)
def test_pem_der_and_openssh_forms(tmp_path: Path, key: PrivateKey, algorithm: str, detail: str) -> None:
    forms = {
        "private.pem": key.private_bytes(PEM, PKCS8, NONE),
        "public.pem": key.public_key().public_bytes(PEM, SPKI),
        "cert.crt": certificate(key).public_bytes(PEM),
        "cert.der": certificate(key).public_bytes(DER),
        "private.der": key.private_bytes(DER, PKCS8, NONE),
        "id_test.pub": key.public_key().public_bytes(OPENSSH, serialization.PublicFormat.OpenSSH) + b" me@host\n",
        "id_test": key.private_bytes(PEM, serialization.PrivateFormat.OpenSSH, NONE),
    }
    for name, data in forms.items():
        folder = tmp_path / name.replace(".", "-")
        folder.mkdir()
        (folder / name).write_bytes(data)
        kind = PRIVATE if "private" in name or name == "id_test" else CERTIFICATE if "cert" in name else PUBLIC
        assert one(folder) == (kind, algorithm, detail), name


def test_private_keys_are_leaks_and_certificates_carry_expiry(tmp_path: Path) -> None:
    (tmp_path / "server.key").write_bytes(P256.private_bytes(PEM, serialization.PrivateFormat.TraditionalOpenSSL, NONE))
    (tmp_path / "chain.pem").write_bytes(
        certificate(P256).public_bytes(PEM) + certificate(RSA_2048, "CA").public_bytes(PEM)
    )
    items = {(i.path, i.subject): i for i in find_keys(tmp_path)}
    key = items[("server.key", "")]
    assert key.leak and key.severity == "high" and key.quantum_vulnerable
    leaf, ca = items[("chain.pem", "app.example")], items[("chain.pem", "CA")]
    assert not leaf.leak and leaf.severity == "low"
    assert str(leaf.expires) == "2027-03-01" and ca.algorithm == "RSA"


def test_jwk_and_jwks(tmp_path: Path) -> None:
    n = RSA_2048.public_key().public_numbers().n
    jwks = {
        "keys": [
            {"kty": "RSA", "n": b64(n, 256), "e": "AQAB", "kid": "1"},
            {"kty": "EC", "crv": "P-256", "x": "x", "y": "y", "d": "secret"},
            {"kty": "OKP", "crv": "Ed25519", "x": "x"},
            {"kty": "oct", "k": "c2VjcmV0"},
        ]
    }
    (tmp_path / "jwks.json").write_text(json.dumps(jwks))
    (tmp_path / "package.json").write_text('{"name": "app"}')
    found = [(i.kind, i.algorithm, i.detail) for i in find_keys(tmp_path)]
    assert found == [(PUBLIC, "RSA", "2048 bits"), (PRIVATE, "ECDSA", "P-256"), (PUBLIC, "Ed25519", "255 bits")]


@pytest.mark.parametrize("n", ["abcde", "!!!!", "é"])
def test_jwk_with_a_malformed_modulus_is_unreadable(tmp_path: Path, n: str) -> None:
    (tmp_path / "key.json").write_text(json.dumps({"kty": "RSA", "n": n, "e": "AQAB"}))
    [item] = find_keys(tmp_path)
    assert (item.kind, item.algorithm, item.detail, item.readable) == (PUBLIC, "unknown", "unreadable", False)


def test_jwk_with_a_line_wrapped_modulus_is_read(tmp_path: Path) -> None:
    n = b64(RSA_2048.public_key().public_numbers().n, 256)
    (tmp_path / "key.json").write_text(json.dumps({"kty": "RSA", "n": f"{n[:64]}\n{n[64:]}\n", "e": "AQAB"}))
    [item] = find_keys(tmp_path)
    assert (item.algorithm, item.detail, item.readable) == ("RSA", "2048 bits", True)


def test_valid_jwks_next_to_a_malformed_one_are_still_reported(tmp_path: Path) -> None:
    n = b64(RSA_2048.public_key().public_numbers().n, 256)
    keys = [{"kty": "RSA", "n": n}, {"kty": "RSA", "n": "abcde"}, {"kty": "EC", "crv": "P-256"}]
    (tmp_path / "jwks.json").write_text(json.dumps({"keys": keys}))
    assert [(i.algorithm, i.detail, i.readable) for i in find_keys(tmp_path)] == [
        ("RSA", "2048 bits", True),
        ("unknown", "unreadable", False),
        ("ECDSA", "P-256", True),
    ]


def test_malformed_private_jwk_is_still_a_leak(tmp_path: Path) -> None:
    (tmp_path / "key.jwk").write_text(json.dumps({"kty": "RSA", "n": "abcde", "e": "AQAB", "d": "made-up"}))
    [item] = find_keys(tmp_path)
    assert item.kind == PRIVATE and item.leak and not item.readable


UNUSABLE_NAMES = {
    "lone surrogate": "P-256\ud800",
    "escape sequence": "\x1b[31mP-256",
    "control character": "P-256\x00",
    "C1 control character": "P-256\x9b",
    "line break": "P-256\n## Heading",
    "trailing line break": "P-256\n",
    "line separator": "P-256\u2028",
    "text direction override": "P-256\u202e",
    "markup": "[P-256](x)",
    "very long": "P" * 10_000,
    "as long as a private key": "A" * 43,
    "empty": "",
    "null": None,
    "number": 256,
    "list": ["P-256"],
    "object": {"d": "made-up"},
}
unusable_names = pytest.mark.parametrize("name", UNUSABLE_NAMES.values(), ids=UNUSABLE_NAMES.keys())


@pytest.mark.parametrize(("private", "kind"), [({}, PUBLIC), ({"d": "made-up"}, PRIVATE)])
@pytest.mark.parametrize("kty", ["EC", "OKP"])
@unusable_names
def test_jwk_with_an_unusable_curve_name_is_unreadable(
    tmp_path: Path, name: object, kty: str, private: dict[str, str], kind: str
) -> None:
    keys = [{"kty": kty, "crv": name, **private}, {"kty": "EC", "crv": "P-256"}]
    (tmp_path / "jwks.json").write_text(json.dumps({"keys": keys}))
    assert [(i.kind, i.algorithm, i.detail, i.readable) for i in find_keys(tmp_path)] == [
        (kind, "unknown", "unreadable", False),
        (PUBLIC, "ECDSA", "P-256", True),
    ]


@pytest.mark.parametrize("kty", ["AKP", "ML-DSA", "ML-KEM", "other"])
@pytest.mark.parametrize("ending", ["\ud800", "\x1b[0m", "\n", "5" * 10_000])
def test_jwk_with_an_unusable_algorithm_name_is_unreadable(tmp_path: Path, kty: str, ending: str) -> None:
    (tmp_path / "key.json").write_text(json.dumps({"kty": kty, "alg": f"ML-DSA-65{ending}", "d": "made-up"}))
    [item] = find_keys(tmp_path)
    assert (item.kind, item.algorithm, item.detail, item.readable) == (PRIVATE, "unknown", "unreadable", False)


@pytest.mark.parametrize("alg", [65, ["ML-DSA-65"], {"d": "made-up"}, True])
def test_jwk_with_an_algorithm_that_is_not_text_is_unreadable(tmp_path: Path, alg: object) -> None:
    (tmp_path / "key.json").write_text(json.dumps({"kty": "AKP", "alg": alg}))
    [item] = find_keys(tmp_path)
    assert (item.algorithm, item.detail, item.readable) == ("unknown", "unreadable", False)


@pytest.mark.parametrize(
    ("jwk", "algorithm", "detail"),
    [
        ({"kty": "EC", "crv": "secp256k1"}, "ECDSA", "secp256k1"),
        ({"kty": "EC", "crv": "BP-256"}, "ECDSA", "BP-256"),
        ({"kty": "EC"}, "ECDSA", "?"),
        ({"kty": "OKP", "crv": "X25519"}, "X25519", "255 bits"),
        ({"kty": "OKP", "crv": "Ed448"}, "Ed448", "448 bits"),
        ({"kty": "OKP"}, "?", "448 bits"),
        ({"kty": "AKP", "alg": "ML-DSA-65"}, "ML-DSA-65", ""),
        ({"kty": "other", "alg": "ML-KEM-768"}, "ML-KEM-768", ""),
        ({"kty": "ML-KEM"}, "ML-KEM", ""),
        ({"kty": "AKP", "alg": None}, "AKP", ""),
    ],
)
def test_jwk_names_are_reported_as_written(tmp_path: Path, jwk: dict[str, object], algorithm: str, detail: str) -> None:
    (tmp_path / "key.json").write_text(json.dumps(jwk))
    [item] = find_keys(tmp_path)
    assert (item.algorithm, item.detail, item.readable) == (algorithm, detail, True)


@pytest.mark.parametrize("depth", [1_000, 50_000, 200_000])
def test_deeply_nested_json_does_not_stop_the_scan(tmp_path: Path, depth: int) -> None:
    (tmp_path / "deep.json").write_text('{"kty": "oct", "alg": ' + "[" * depth + "]" * depth + "}")
    (tmp_path / "key.json").write_text('{"kty": "EC", "crv": "P-256"}')
    assert [item.path for item in find_keys(tmp_path)] == ["key.json"]


def test_a_huge_number_does_not_hide_the_other_keys(tmp_path: Path) -> None:
    huge = "9" * 5_000
    (tmp_path / "jwks.json").write_text(
        f'{{"keys": [{{"kty": "EC", "crv": {huge}}}, {{"kty": "EC", "crv": "P-256", "d": "made-up"}}]}}'
    )
    labels = [item.label for item in find_keys(tmp_path)]
    assert labels == ["public key  unknown unreadable", "private key  ECDSA P-256"]


def test_long_curve_names_are_kept(tmp_path: Path) -> None:
    (tmp_path / "curve.json").write_text('{"kty": "EC", "crv": "brainpoolP512r1"}')
    assert [item.label for item in find_keys(tmp_path)] == ["public key  ECDSA brainpoolP512r1"]


def test_encrypted_and_broken_keys_are_listed_as_unreadable(tmp_path: Path) -> None:
    password = serialization.BestAvailableEncryption(b"pw")
    (tmp_path / "enc.pem").write_bytes(RSA_2048.private_bytes(PEM, PKCS8, password))
    (tmp_path / "legacy.pem").write_bytes(
        RSA_2048.private_bytes(PEM, serialization.PrivateFormat.TraditionalOpenSSL, password)
    )
    (tmp_path / "broken.pem").write_text("-----BEGIN PRIVATE KEY-----\nAAAA\n-----END PRIVATE KEY-----\n")
    items = find_keys(tmp_path)
    assert [(i.path, i.kind, i.readable) for i in items] == [
        ("broken.pem", PRIVATE, False),
        ("enc.pem", PRIVATE, False),
        ("legacy.pem", PRIVATE, False),
    ]
    assert all(i.leak for i in items)


def test_no_key_material_is_kept(tmp_path: Path) -> None:
    data = P256.private_bytes(PEM, PKCS8, NONE)
    (tmp_path / "k.pem").write_bytes(data)
    [item] = find_keys(tmp_path)
    body = "".join(data.decode().splitlines()[1:-1])
    assert not any(body[:20] in str(value) for value in vars(item).values())


def test_text_that_only_mentions_keys_is_ignored(tmp_path: Path) -> None:
    (tmp_path / "rules.yaml").write_text(
        "patterns: ['^(ssh-rsa|ssh-ed25519) AAAA', '^-----BEGIN RSA PRIVATE KEY-----']\n"
    )
    (tmp_path / "node_modules").mkdir()
    (tmp_path / "node_modules" / "k.pem").write_bytes(P256.private_bytes(PEM, PKCS8, NONE))
    assert find_keys(tmp_path) == []
