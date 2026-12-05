from pathlib import Path

from pq_readiness.rules import parse_rules
from pq_readiness.scanner import scan

RULES = parse_rules(
    "- {id: rsa, title: RSA, algorithm: RSA, category: key, severity: high, files: ['*.py'], patterns: [RSA], fix: x}",
    "t.yaml",
)


def test_scan_finds_lines_and_skips_noise(tmp_path: Path) -> None:
    (tmp_path / "app.py").write_text("ok\nkey = RSA.generate()\n")
    (tmp_path / "notes.txt").write_text("RSA")  # rule only applies to *.py
    (tmp_path / "node_modules").mkdir()
    (tmp_path / "node_modules" / "dep.py").write_text("RSA")
    (tmp_path / "blob.py").write_bytes(b"RSA\0binary")
    [finding] = scan(tmp_path, RULES)
    assert (finding.path, finding.line, finding.snippet) == ("app.py", 2, "key = RSA.generate()")


def test_rank_puts_key_exchange_first() -> None:
    from pq_readiness.scanner import Finding, rank

    def finding(category: str, severity: str, path: str) -> Finding:
        [rule] = parse_rules(
            f"- {{id: r, title: t, algorithm: a, category: {category}, severity: {severity}, patterns: [x], fix: f}}",
            "t",
        )
        return Finding(rule, path, 1, "")

    ranked = rank(
        [finding("signature", "high", "a"), finding("key-exchange", "medium", "b"), finding("key", "high", "c")]
    )
    assert [f.path for f in ranked] == ["b", "c", "a"]
