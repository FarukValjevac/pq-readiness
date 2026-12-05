"""Every built-in rule: one line it must match and one it must not."""

from pathlib import Path

import pytest

from pq_readiness.rules import load_rules

RULES = {r.id: r for r in load_rules()}

CASES: list[tuple[str, str, str, str]] = [
    # (rule id, file name, matching line, non-matching line)
    ("jwt-rsa", "auth.py", 'jwt.encode(p, key, algorithm="RS256")', 'algorithm="HS256"'),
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
