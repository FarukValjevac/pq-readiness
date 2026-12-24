import io
import json

import pytest

from pq_readiness.libraries import Library
from pq_readiness.plan import generate, inventory, openai_compatible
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


def test_model_answer_text_is_the_plan(monkeypatch: pytest.MonkeyPatch) -> None:
    answer = json.dumps({"choices": [{"message": {"content": "1. Replace it [F1] \u2713"}}]}).encode()
    monkeypatch.setattr("urllib.request.urlopen", lambda *args, **kwargs: io.BytesIO(answer))
    assert openai_compatible()("prompt") == "1. Replace it [F1] \u2713"


def test_grounded_plan_passes_unchanged() -> None:
    from pq_readiness.plan import with_grounding_note

    items = inventory([Finding(RULE, "auth.py", 4, "")], [])
    assert with_grounding_note("1. Replace RSA [F1]", items) == ("1. Replace RSA [F1]", True)


def test_invented_and_missing_ids_are_flagged() -> None:
    from pq_readiness.plan import check_grounding, with_grounding_note

    items = inventory([Finding(RULE, "a.py", 1, ""), Finding(RULE, "b.py", 2, "")], [])
    assert check_grounding("Fix [F1] and [F7]", items) == (["F7"], ["F2"])
    text, grounded = with_grounding_note("Fix [F1] and [F7]", items)
    assert not grounded and "F7" in text and "Not covered: F2 RSA key (RSA) at b.py:2" in text
