from pathlib import Path

from pq_readiness.keys import find_keys
from pq_readiness.rules import parse_rules
from pq_readiness.runtimes import find_runtimes
from pq_readiness.scanner import excluded, scan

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


def test_excluded_matches_folders_files_and_double_star() -> None:
    assert excluded("tests/fixtures/lockfiles/go.mod", ["tests/fixtures"])
    assert excluded("tests/fixtures/lockfiles/go.mod", ["tests/fixtures/*"])
    assert excluded("a/b/vendor/x.py", ["**/vendor"])
    assert excluded("keys/dev.pem", ["*.pem"]) and excluded("dev.pem", ["*.pem"])
    assert excluded("src/app.py", ["tests/fixtures", "**/vendor"]) is False


def test_exclude_skips_files_for_rules_keys_libraries_and_runtimes(tmp_path: Path) -> None:
    for folder in (tmp_path / "app", tmp_path / "tests" / "fixtures"):
        folder.mkdir(parents=True)
        (folder / "a.py").write_text("key = RSA.generate()\n")
        (folder / "go.mod").write_text("module x\n\ngo 1.23.4\n")
        (folder / "broken.pem").write_text("-----BEGIN PRIVATE KEY-----\nAAAA\n-----END PRIVATE KEY-----\n")
    rules = RULES
    everything = {f.path for f in scan(tmp_path, rules)}
    assert {"app/a.py", "tests/fixtures/a.py"} <= everything
    kept = {f.path for f in scan(tmp_path, rules, ["./tests/fixtures/"])}
    assert "app/a.py" in kept and not any(p.startswith("tests/") for p in kept)
    assert [r.file for r in find_runtimes(tmp_path, ["tests/fixtures"])] == ["app/go.mod"]
    assert all(not k.path.startswith("tests/") for k in find_keys(tmp_path, ["tests/fixtures"]))
    assert find_keys(tmp_path, ["tests/fixtures"])
