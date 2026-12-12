from pathlib import Path

import pytest

from pq_readiness.rules import _REQUIRED, RuleError, load_rules, parse_rules

VALID = """
- id: jwt-rs256
  title: JWT signed with RS256
  algorithm: RSA
  category: signature
  severity: medium
  files: ["*.py"]
  patterns: ['["'']RS256["'']']
  fix: >
    Plan a move to ML-DSA
    once libraries support it.
"""


def test_valid_rule() -> None:
    [rule] = parse_rules(VALID, "test.yaml")
    assert rule.id == "jwt-rs256" and rule.fix == "Plan a move to ML-DSA once libraries support it."
    assert rule.applies_to(Path("app/auth.py")) and not rule.applies_to(Path("app/auth.ts"))
    assert rule.patterns[0].search('jwt.encode(p, k, algorithm="RS256")')


@pytest.mark.parametrize(
    ("text", "message"),
    [
        ("not: a list", "must contain a list"),
        ("- id: x\n  title: t", "missing algorithm"),
        (VALID.replace("severity: medium", "severity: urgent"), "severity must be one of"),
        (VALID.replace("category: signature", "category: misc"), "category must be one of"),
        (VALID.replace("id: jwt-rs256", "id: JWT_RS256"), "kebab-case"),
        (VALID.replace("files:", "extensions:"), "unknown keys: extensions"),
        (VALID.replace("""['["'']RS256["'']']""", "['([']"), "invalid pattern"),
        ("- [unclosed", "not valid YAML"),
    ],
)
def test_invalid_rules_are_explained(text: str, message: str) -> None:
    with pytest.raises(RuleError, match=message):
        parse_rules(text, "bad.yaml")


def test_duplicate_ids_across_files_are_rejected(tmp_path: Path) -> None:
    extra = tmp_path / "extra.yaml"
    extra.write_text(VALID)
    other = tmp_path / "other.yaml"
    other.write_text(VALID)
    with pytest.raises(RuleError, match="defined in"):
        load_rules([extra, other])


def test_builtin_rules_load() -> None:
    load_rules()  # an empty built-in set is fine at this point; later rules must stay valid


def test_rules_readme_documents_required_fields() -> None:
    readme = Path(__file__).resolve().parents[1] / "src" / "pq_readiness" / "rules" / "README.md"
    content = readme.read_text(encoding="utf-8")
    for key in _REQUIRED:
        assert f"`{key}`" in content, f"Rules README is missing required field `{key}`"
