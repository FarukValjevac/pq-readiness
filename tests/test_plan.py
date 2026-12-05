import json

from pq_readiness.libraries import Library
from pq_readiness.plan import generate, inventory
from pq_readiness.rules import parse_rules
from pq_readiness.scanner import Finding

[RULE] = parse_rules(
    "- {id: r, title: RSA key, algorithm: RSA, category: key, severity: high, patterns: [x], fix: use ML-KEM}", "t"
)


def test_inventory_numbers_items_and_never_sends_code() -> None:
    items = inventory(
        [Finding(RULE, "auth.py", 4, "SECRET_CODE_LINE")],
        [Library("npm", "jsonwebtoken", "9.0.2", "package-lock.json", "classical-only", "JWT only")],
    )
    assert [i["id"] for i in items] == ["F1", "F2"]
    assert "SECRET_CODE_LINE" not in json.dumps(items)


def test_generate_passes_the_inventory_to_the_model() -> None:
    seen: list[str] = []

    def model(prompt: str) -> str:
        seen.append(prompt)
        return "1. Replace RSA [F1]"

    plan = generate(inventory([Finding(RULE, "auth.py", 4, "")], []), model)
    assert plan == "1. Replace RSA [F1]" and '"where": "auth.py:4"' in seen[0]
