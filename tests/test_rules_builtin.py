"""Every built-in rule: one line it must match and one it must not."""

from pathlib import Path

import pytest

from pq_readiness.rules import load_rules

RULES = {r.id: r for r in load_rules()}

CASES: list[tuple[str, str, str, str]] = [
    # (rule id, file name, matching line, non-matching line)
    ("jwt-rsa", "auth.py", 'jwt.encode(p, key, algorithm="RS256")', 'algorithm="HS256"'),
    ("rsa-keygen", "keys.py", "rsa.generate_private_key(public_exponent=65537, key_size=2048)", "aes.encrypt(x)"),
    ("rsa-keygen", "Keys.java", 'KeyPairGenerator.getInstance("RSA")', 'KeyPairGenerator.getInstance("ML-DSA")'),
    ("ecdsa-keygen", "sign.ts", "generateKeyPairSync('ec', { namedCurve: 'P-256' })", "generateKeyPairSync('ed448')"),
    ("ecdh-dh-key-exchange", "kex.js", "const ecdh = crypto.createECDH('prime256v1')", "crypto.createHash('sha256')"),
    ("ecdh-dh-key-exchange", "Kex.cs", "using var ecdh = ECDiffieHellman.Create();", "MLKem.GenerateKey()"),
    (
        "tls-classical-groups",
        "nginx.conf",
        "ssl_ecdh_curve X25519:prime256v1;",
        "ssl_ecdh_curve X25519MLKEM768:X25519;",
    ),
    ("tls-legacy-protocol", "nginx.conf", "ssl_protocols TLSv1.2 TLSv1.3;", "ssl_protocols TLSv1.3;"),
    ("ssh-classical-key", "deploy_key.pub", "ssh-ed25519 AAAAC3Nza user@host", "# ssh-ed25519 notes"),
    ("ssh-classical-key", "id_rsa", "-----BEGIN RSA PRIVATE KEY-----", "-----BEGIN PUBLIC KEY-----"),
    ("jwt-ecdsa", "auth.ts", "sign(p, key, { algorithm: 'ES256' })", "algorithm: 'EDDSA'"),
]


@pytest.mark.parametrize(("rule_id", "file", "hit", "miss"), CASES)
def test_rule(rule_id: str, file: str, hit: str, miss: str) -> None:
    rule = RULES[rule_id]
    assert rule.applies_to(Path(file))
    assert any(p.search(hit) for p in rule.patterns), hit
    assert not any(p.search(miss) for p in rule.patterns), miss


def test_every_rule_has_a_case() -> None:
    assert {c[0] for c in CASES} == set(RULES)


def test_sample_app_has_exactly_the_expected_findings() -> None:
    from pq_readiness.scanner import scan

    found = {(f.path, f.line, f.rule.id) for f in scan(Path(__file__).parent / "fixtures" / "sample-app", load_rules())}
    assert found == {
        ("auth.py", 4, "rsa-keygen"),
        ("auth.py", 5, "jwt-rsa"),
        ("nginx.conf", 2, "tls-legacy-protocol"),
        ("nginx.conf", 3, "tls-classical-groups"),
    }
