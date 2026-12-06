"""Hard-coded or configurable: literal and configured variants per language, and lines that show neither."""

import pytest

from pq_readiness.agility import CONFIGURABLE, HARD_CODED, UNKNOWN, classify, label
from pq_readiness.rules import parse_rules
from pq_readiness.scanner import Finding

[RULE] = parse_rules("- {id: r, title: t, algorithm: RSA, category: key, severity: high, patterns: [x], fix: f}", "t")


def kind(path: str, line: str) -> str:
    return classify(Finding(RULE, path, 1, line))


@pytest.mark.parametrize(
    ("path", "hard_coded", "configured"),
    [
        ("auth.py", 'jwt.encode(p, key, algorithm="RS256")', 'jwt.encode(p, key, algorithm=os.environ["JWT_ALG"])'),
        (
            "keys.py",
            "rsa.generate_private_key(public_exponent=65537, key_size=2048)",
            "algorithm = settings.JWT_ALGORITHM",
        ),
        ("auth.ts", "jwt.sign(p, key, { algorithm: 'ES256' })", "jwt.sign(p, key, { algorithm: process.env.JWT_ALG })"),
        ("kex.js", "crypto.createECDH('prime256v1')", "crypto.generateKeyPairSync(config.keyType, opts)"),
        ("Keys.java", 'KeyPairGenerator.getInstance("RSA")', 'KeyPairGenerator.getInstance(System.getenv("KEY_ALG"))'),
        ("Signer.java", 'Jwts.builder().signWith(key, "ES256")', '@Value("${jwt.algorithm}") String algorithm;'),
        ("Kex.cs", "using var ecdh = ECDiffieHellman.Create();", 'var alg = Configuration["Jwt:Algorithm"];'),
        ("Tokens.cs", 'new SigningCredentials(key, "RS256")', 'Environment.GetEnvironmentVariable("JWT_ALG")'),
        ("kex.go", "key, _ := ecdh.P256().GenerateKey(rand.Reader)", 'alg := viper.GetString("jwt.algorithm")'),
        ("sign.go", 'jwt.GetSigningMethod("RS256")', 'jwt.GetSigningMethod(os.Getenv("JWT_ALG"))'),
    ],
)
def test_literal_and_configured_variants(path: str, hard_coded: str, configured: str) -> None:
    assert kind(path, hard_coded) == HARD_CODED, hard_coded
    assert kind(path, configured) == CONFIGURABLE, configured


@pytest.mark.parametrize(
    ("path", "line"),
    [
        ("auth.py", "token = jwt.encode(payload, key, algorithm=ALG)"),
        ("auth.ts", "jwt.sign(p, key, options)"),
        ("Keys.java", "KeyPairGenerator.getInstance(algorithm)"),
        ("setup.sh", "ssh-keygen -t $KEY_TYPE -f key"),
    ],
)
def test_lines_that_show_neither_are_unknown(path: str, line: str) -> None:
    assert kind(path, line) == UNKNOWN
    assert label(Finding(RULE, path, 1, line)) == "source unknown"


@pytest.mark.parametrize("path", ["nginx.conf", "sshd_config", "config.yaml", ".env", "pom.xml"])
def test_settings_in_configuration_files_are_configurable(path: str) -> None:
    assert kind(path, "ssl_ecdh_curve X25519:prime256v1;") == CONFIGURABLE
