"""Upgrade advice and runtimes in every output."""

import json
from datetime import UTC, datetime
from pathlib import Path

import jsonschema
import pytest

from pq_readiness import plan
from pq_readiness.cli import main
from pq_readiness.libraries import find_libraries
from pq_readiness.report import render_repo_markdown
from pq_readiness.runtimes import find_runtimes
from pq_readiness.sarif import build_sarif

HERE = Path(__file__).parent
LOCKFILES = HERE / "fixtures" / "lockfiles"
NOW = datetime(2026, 12, 6, tzinfo=UTC)


def libraries() -> dict[str, str]:
    return {lib.name: lib.action for lib in find_libraries(LOCKFILES)}


def test_libraries_name_the_upgrade_or_the_replacement() -> None:
    actions = libraries()
    assert actions["jose"] == "Upgrade to 6.1.0 or newer."
    assert actions["jsonwebtoken"].startswith(("Move to jose 6.1+ for ML-DSA tokens.", "Keep tokens short-lived"))
    assert actions["node-forge"] == "Use node:crypto on Node.js 24.7+ (ML-KEM, ML-DSA)."
    assert actions["@noble/post-quantum"] == ""  # nothing to do


def test_markdown_shows_actions_sources_and_runtimes(tmp_path: Path) -> None:
    (tmp_path / ".nvmrc").write_text("22\n")
    md = render_repo_markdown(
        "app", [], find_libraries(LOCKFILES), NOW, runtimes=find_runtimes(tmp_path) + find_runtimes(LOCKFILES)
    )
    assert "| Library | Version | Status | Where | Note | Action | Source |" in md
    assert "| Upgrade to 6.1.0 or newer. | [source](https://github.com/panva/jose/releases/tag/v6.1.0) |" in md
    assert "| Runtimes that need an upgrade | 2 of 2 |" in md
    assert "| Node.js | 22 | .nvmrc | upgrade | Upgrade Node.js to 24.7.0 or newer:" in md
    assert "[source](https://go.dev/doc/go1.24)" in md


def test_sarif_with_runtimes_validates(tmp_path: Path) -> None:
    (tmp_path / "go.mod").write_text("module m\ngo 1.22\n")
    sarif = build_sarif([], find_libraries(LOCKFILES), [], find_runtimes(tmp_path))
    jsonschema.validate(sarif, json.loads((HERE / "schemas" / "sarif-schema-2.1.0.json").read_text()))
    results = {r["ruleId"]: r["message"]["text"] for r in sarif["runs"][0]["results"]}
    assert "Upgrade Go to 1.24 or newer" in results["runtime-upgrade"]
    assert "Source: https://" in results["library-upgrade"]


def test_plan_inventory_includes_runtimes_and_library_actions(tmp_path: Path) -> None:
    (tmp_path / ".nvmrc").write_text("20\n")
    items = plan.inventory([], find_libraries(LOCKFILES), runtimes=find_runtimes(tmp_path))
    runtime = next(i for i in items if i["category"] == "runtime")
    assert runtime["where"] == ".nvmrc" and "24.7.0" in runtime["fix"]
    assert any(i["fix"].startswith("Upgrade to 6.1.0 or newer.") for i in items)


def test_cli_fails_on_an_old_runtime_and_the_baseline_accepts_it(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    app = tmp_path / "app"
    app.mkdir()
    (app / ".nvmrc").write_text("20\n")
    assert main(["repo", str(app)]) == 1
    out = capsys.readouterr().out
    assert "Node.js 20 upgrade (.nvmrc)" in " ".join(out.split()) and "1 of 1 runtime(s) need an upgrade" in out
    base = tmp_path / "b.json"
    main(["repo", str(app), "--write-baseline", str(base)])
    assert main(["repo", str(app), "--baseline", str(base)]) == 0
    (app / "go.mod").write_text("module m\ngo 1.22\n")
    assert main(["repo", str(app), "--baseline", str(base)]) == 1
    assert "NEW  go.mod  Go 1.22 (upgrade to 1.24)" in capsys.readouterr().out


def test_a_current_runtime_passes(tmp_path: Path) -> None:
    (tmp_path / ".nvmrc").write_text("24.8.0\n")
    assert main(["repo", str(tmp_path)]) == 0
