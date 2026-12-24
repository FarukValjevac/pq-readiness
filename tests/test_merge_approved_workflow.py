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


def _pull(**changes: object) -> dict[str, object]:
    pull: dict[str, object] = {
        "number": 7,
        "draft": False,
        "mergeable_state": "clean",
        "user": {"login": "contributor"},
        "head": {"ref": "fix-typo", "sha": HEAD},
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
        (_pull(head={"ref": "release-please--branches--main", "sha": HEAD}), [_review("APPROVED")], False),
    ],
)
def test_only_approved_pull_requests_with_passing_checks_are_merged(
    tmp_path: Path, pull: dict[str, object], reviews: list[dict[str, object]], merged: bool
) -> None:
    workflow = Path(__file__).resolve().parents[1] / ".github" / "workflows" / "merge-approved.yml"
    script = yaml.safe_load(workflow.read_text(encoding="utf-8"))["jobs"]["merge"]["steps"][0]["run"]
    (tmp_path / "pulls.json").write_text(json.dumps([pull, _pull(number=8)]), encoding="utf-8")
    (tmp_path / "reviews.json").write_text(json.dumps(reviews), encoding="utf-8")
    gh = tmp_path / "gh"
    gh.write_text(
        """#!/bin/bash
set -euo pipefail
if [ "$1" != api ]; then echo "$*" >> calls; exit 0; fi
if [ "$2" = repos/owner/repo/pulls/7 ]; then jq -r ".[0]$4" pulls.json; exit 0; fi
case "$3" in
  */8/reviews*) exit 1 ;;
  */reviews*) file=reviews.json ;;
  *) file=pulls.json ;;
esac
test "$4" = --jq
jq -r "$5" "$file"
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
    recorded = calls.read_text(encoding="utf-8").splitlines() if calls.exists() else []
    expected = [f"pr merge 7 -R owner/repo --squash --match-head-commit {HEAD}"] + [
        f"workflow run {name} -R owner/repo --ref main"
        for name in ("release-please.yml", "ci.yml", "self-check.yml", "codeql.yml")
    ]
    assert recorded == (expected if merged else [])
