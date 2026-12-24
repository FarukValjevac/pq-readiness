"""Which pull requests are merged after an approval, with a fake `gh` that answers from JSON and records the merges."""

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

HEAD = "a" * 40
OLD = "b" * 40


STARTED = [
    f"workflow run {name} -R owner/repo --ref main"
    for name in ("release-please.yml", "ci.yml", "self-check.yml", "codeql.yml")
]
MERGED = [f"pr merge 7 -R owner/repo --squash --match-head-commit {HEAD}", *STARTED]


def _pull(**changes: object) -> dict[str, object]:
    pull: dict[str, object] = {
        "number": 7,
        "draft": False,
        "mergeable_state": "clean",
        "user": {"login": "contributor"},
        "head": {"ref": "fix-typo", "sha": HEAD, "repo": {"full_name": "someone/repo"}},
    }
    return pull | changes


def _review(state: str, commit: str = HEAD, user: str = "maintainer") -> dict[str, object]:
    return {"user": {"login": user}, "state": state, "commit_id": commit}


@pytest.mark.skipif(sys.platform == "win32" or not shutil.which("jq"), reason="needs bash and jq")
@pytest.mark.parametrize(
    ("pull", "reviews", "merged"),
    [
        (_pull(), [_review("APPROVED")], True),
        (_pull(), [_review("CHANGES_REQUESTED", OLD), _review("APPROVED"), _review("COMMENTED")], True),
        (_pull(), [], False),
        (_pull(), [_review("APPROVED", OLD)], False),
        (_pull(), [_review("APPROVED"), _review("CHANGES_REQUESTED")], False),
        (_pull(), [_review("DISMISSED")], False),
        (_pull(), [_review("APPROVED", user="someone-else")], False),
        (_pull(draft=True), [_review("APPROVED")], False),
        (_pull(mergeable_state="unstable"), [_review("APPROVED")], False),
        (_pull(mergeable_state="blocked"), [_review("APPROVED")], False),
        (_pull(mergeable_state="dirty"), [_review("APPROVED")], False),
        (_pull(user={"login": "github-actions[bot]"}), [_review("APPROVED")], False),
    ],
)
def test_only_approved_pull_requests_with_passing_checks_are_merged(
    tmp_path: Path, pull: dict[str, object], reviews: list[dict[str, object]], merged: bool
) -> None:
    assert _calls(tmp_path, [pull, _pull(number=8)], reviews) == (MERGED if merged else [])


def _release(repo: str = "owner/repo") -> dict[str, object]:
    head = {"ref": "release-please--branches--main", "sha": HEAD, "repo": {"full_name": repo}}
    return _pull(user={"login": "github-actions[bot]"}, head=head, mergeable_state="unstable")


def _check(name: str, conclusion: str | None = "success", app: str = "github-actions") -> dict[str, object]:
    return {"name": name, "conclusion": conclusion, "app": {"slug": app}}


GREEN = [_check("check"), _check("scan"), _check("CodeQL", "neutral", "github-advanced-security")]


@pytest.mark.skipif(sys.platform == "win32" or not shutil.which("jq"), reason="needs bash and jq")
@pytest.mark.parametrize(
    ("pull", "reviews", "checks", "notes", "merged"),
    [
        (_release(), [_review("APPROVED")], GREEN, "success", True),
        (_release(), [], GREEN, "success", False),
        (_release(), [_review("APPROVED", OLD)], GREEN, "success", False),
        (_release(), [_review("APPROVED"), _review("DISMISSED")], GREEN, "success", False),
        (_release(), [_review("APPROVED")], [], "success", False),
        (_release(), [_review("APPROVED")], [_check("check")], "success", False),
        (_release(), [_review("APPROVED")], [*GREEN, _check("scan", "failure")], "success", False),
        (_release(), [_review("APPROVED")], [_check("check"), _check("scan", None)], "success", False),
        (_release(), [_review("APPROVED")], [_check("check"), _check("scan", app="other")], "success", False),
        (_release(), [_review("APPROVED")], GREEN, None, False),
        (_release(), [_review("APPROVED")], GREEN, "failure", False),
        (_release(repo="someone/repo"), [_review("APPROVED")], GREEN, "success", False),
    ],
)
def test_the_release_pull_request_needs_approval_required_checks_and_current_notes(
    tmp_path: Path,
    pull: dict[str, object],
    reviews: list[dict[str, object]],
    checks: list[dict[str, object]],
    notes: str | None,
    merged: bool,
) -> None:
    assert _calls(tmp_path, [pull], reviews, checks, notes) == (MERGED if merged else [])


@pytest.mark.skipif(sys.platform == "win32" or not shutil.which("jq"), reason="needs bash and jq")
def test_a_release_waits_when_the_same_run_merged_something_else(tmp_path: Path) -> None:
    release = _release() | {"number": 9}
    assert _calls(tmp_path, [_pull(), release], [_review("APPROVED")], GREEN, "success") == MERGED


@pytest.mark.skipif(sys.platform == "win32" or not shutil.which("jq"), reason="needs bash and jq")
def test_workflows_are_started_when_the_newest_commit_on_main_has_no_run(tmp_path: Path) -> None:
    assert _calls(tmp_path, [_release()], [_review("APPROVED")], GREEN, runs=0) == STARTED


def _calls(
    tmp_path: Path,
    pulls: list[dict[str, object]],
    reviews: list[dict[str, object]],
    checks: list[dict[str, object]] | None = None,
    notes: str | None = None,
    runs: int = 1,
) -> list[str]:
    """Run the workflow's script; the calls that change something. Reading the reviews of #8 always fails."""
    workflow = Path(__file__).resolve().parents[1] / ".github" / "workflows" / "merge-approved.yml"
    script = yaml.safe_load(workflow.read_text(encoding="utf-8"))["jobs"]["merge"]["steps"][0]["run"]
    answers = {
        "pulls": pulls,
        "reviews": reviews,
        "checks": {"check_runs": checks or []},
        "main": {"sha": OLD},
        "runs": {"total_count": runs, "workflow_runs": [{"conclusion": notes}] * runs},
    }
    for name, answer in answers.items():
        (tmp_path / f"{name}.json").write_text(json.dumps(answer), encoding="utf-8")
    gh = tmp_path / "gh"
    gh.write_text(
        """#!/bin/bash
set -euo pipefail
if [ "$1" != api ]; then echo "$*" >> calls; exit 0; fi
shift
if [ "$1" = --paginate ]; then shift; fi
test "$2" = --jq
case "$1" in
  repos/owner/repo/pulls\\?*) file=pulls.json ;;
  repos/owner/repo/pulls/8/reviews*) exit 1 ;;
  repos/owner/repo/pulls/*/reviews*) file=reviews.json ;;
  repos/owner/repo/pulls/7) jq ".[0]" pulls.json > pull.json; file=pull.json ;;
  repos/owner/repo/commits/aaaa*/check-runs*) file=checks.json ;;
  repos/owner/repo/commits/main) file=main.json ;;
  repos/owner/repo/actions/workflows/release-please.yml/runs\\?head_sha=bbbb*) file=runs.json ;;
  *) exit 1 ;;
esac
jq -r "$3" "$file"
""",
        encoding="utf-8",
    )
    gh.chmod(0o755)
    result = subprocess.run(
        ["bash", "--noprofile", "--norc", "-eo", "pipefail", "-c", script],
        cwd=tmp_path,
        env={
            **os.environ,
            "PATH": f"{tmp_path}{os.pathsep}{os.environ['PATH']}",
            "REPO": "owner/repo",
            "MAINTAINER": "maintainer",
        },
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    calls = tmp_path / "calls"
    return calls.read_text(encoding="utf-8").splitlines() if calls.exists() else []
