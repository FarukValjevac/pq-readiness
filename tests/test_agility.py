"""Hard-coded or configurable: literal and configured variants per language, and lines that show neither."""

from pathlib import Path

import pytest

from pq_readiness.agility import CONFIGURABLE, HARD_CODED, UNKNOWN, classify, indicators, label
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


SAMPLE = Path(__file__).parent / "fixtures" / "sample-app"


def test_indicators_for_the_sample_app() -> None:
    from pq_readiness.rules import load_rules
    from pq_readiness.scanner import scan

    values = {i.key: i.value for i in indicators(scan(SAMPLE, load_rules()))}
    assert values == {
        "hard-coded-share": "60 % (3 hard-coded, 2 configurable, 0 source unknown)",
        "spread": "2 file(s), 4 algorithm(s): ECDH, JWT, RSA, TLS",
        "key-exchange-settings": "1 classical only, 0 hybrid not first, 0 without fallback",
    }


def test_settings_indicator_counts_each_kind() -> None:
    def finding(rule_id: str) -> Finding:
        [rule] = parse_rules(
            f"- {{id: {rule_id}, title: t, algorithm: ECDH, category: key-exchange, severity: high, "
            "patterns: [x], fix: f}",
            "t",
        )
        return Finding(rule, "nginx.conf", 1, "")

    found = [finding("tls-hybrid-not-first"), finding("ssh-kex-no-fallback"), finding("ssh-kex-no-fallback")]
    [_, _, settings] = indicators(found)
    assert settings.value == "0 classical only, 1 hybrid not first, 2 without fallback"
    assert settings.next_step.startswith("Offer X25519MLKEM768")


def test_no_findings_means_no_share_and_nothing_to_change() -> None:
    hard, spread, settings = indicators([])
    assert hard.value.startswith("n/a") and spread.value == "0 file(s), 0 algorithm(s)"
    assert settings.next_step == "No key-exchange settings to change were found."


def test_report_and_cbom_carry_the_indicators() -> None:
    import json
    from datetime import UTC, datetime

    from cyclonedx.schema import SchemaVersion
    from cyclonedx.validation.json import JsonStrictValidator

    from pq_readiness.cbom import build_cbom
    from pq_readiness.report import render_repo_markdown
    from pq_readiness.rules import load_rules
    from pq_readiness.scanner import scan

    findings = scan(SAMPLE, load_rules())
    md = render_repo_markdown("sample-app", findings, [], datetime(2026, 12, 6, tzinfo=UTC))
    assert "## Crypto agility" in md and "no combined score" in md
    assert "| Hard-coded uses | 60 % (3 hard-coded, 2 configurable, 0 source unknown) | How many uses" in md
    bom = build_cbom(findings)
    assert JsonStrictValidator(SchemaVersion.V1_6).validate_str(json.dumps(bom)) is None
    names = {p["name"] for p in bom["metadata"]["properties"]}
    assert names == {f"pq-readiness:agility:{k}" for k in ("hard-coded-share", "spread", "key-exchange-settings")}
    assert "properties" not in build_cbom([])["metadata"]
