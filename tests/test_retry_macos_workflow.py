"""When the release's macOS check is started again, with a fake `gh` that answers from JSON and records the retry."""

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

WORKFLOWS = Path(__file__).resolve().parents[1] / ".github" / "workflows"
NO_RUNNER = "The job was not acquired by Runner of type hosted even after multiple attempts"
RETRY = ["-X POST repos/owner/repo/actions/jobs/7/rerun --silent"]

pytestmark = pytest.mark.skipif(sys.platform == "win32" or not shutil.which("jq"), reason="needs bash and jq")


def _job(conclusion: str = "cancelled", steps: int = 0, name: str = "verify-macos") -> dict[str, object]:
    return {"id": 7, "name": name, "conclusion": conclusion, "steps": [{}] * steps}


@pytest.mark.parametrize(
    ("job", "message", "attempt", "retried"),
    [
        (_job(), NO_RUNNER, 1, True),
        (_job(), NO_RUNNER, 4, True),
        (_job(), NO_RUNNER, 5, False),
        (_job(), "The run was canceled by @maintainer.", 1, False),
        (_job("failure", 5), "Process completed with exit code 1.", 1, False),
        (_job("cancelled", 5), "The job has exceeded the maximum execution time of 20m0s", 1, False),
        (_job("success", 5), "", 1, False),
        (_job(name="publish"), NO_RUNNER, 1, False),
    ],
)
def test_only_a_check_without_a_runner_is_retried(
    tmp_path: Path, job: dict[str, object], message: str, attempt: int, retried: bool
) -> None:
    result, calls = _run(tmp_path, job, message, attempt)
    assert result.returncode == 0, result.stderr
    assert calls == (RETRY if retried else [])
    assert ("::warning::No macOS runner" in result.stdout) == (attempt == 5)


@pytest.mark.parametrize(("path", "status"), [("ci.yml", "completed"), ("release.yml", "in_progress")])
def test_other_and_unfinished_runs_are_refused(tmp_path: Path, path: str, status: str) -> None:
    result, calls = _run(tmp_path, _job(), NO_RUNNER, 1, path, status)
    assert result.returncode == 1
    assert calls == []


def test_the_names_match_the_release_workflow() -> None:
    release = yaml.safe_load((WORKFLOWS / "release.yml").read_text(encoding="utf-8"))
    retry = yaml.safe_load((WORKFLOWS / "retry-macos.yml").read_text(encoding="utf-8"))
    assert "verify-macos" in release["jobs"]
    # YAML 1.1 reads the key `on` as true.
    assert retry[True]["workflow_run"]["workflows"] == [release["name"]]


def _run(
    tmp_path: Path,
    job: dict[str, object],
    message: str,
    attempt: int,
    path: str = "release.yml",
    status: str = "completed",
) -> tuple[subprocess.CompletedProcess[str], list[str]]:
    step = yaml.safe_load((WORKFLOWS / "retry-macos.yml").read_text(encoding="utf-8"))["jobs"]["retry"]["steps"][0]
    answers: dict[str, object] = {
        "run": {"path": f".github/workflows/{path}", "status": status, "run_attempt": attempt},
        "jobs": {"jobs": [{"id": 1, "name": "build", "conclusion": "success", "steps": [{}]}, job]},
        "annotations": [{"message": message}, {"message": "Due to capacity constraints, expect longer queue times."}],
    }
    for name, answer in answers.items():
        (tmp_path / f"{name}.json").write_text(json.dumps(answer), encoding="utf-8")
    gh = tmp_path / "gh"
    gh.write_text(
        """#!/bin/bash
set -euo pipefail
test "$1" = api
shift
if [ "$1" = -X ]; then echo "$*" >> calls; exit 0; fi
test "$2" = --jq
case "$1" in
  repos/owner/repo/actions/runs/42) file=run.json ;;
  repos/owner/repo/actions/runs/42/jobs\\?*) file=jobs.json ;;
  repos/owner/repo/check-runs/7/annotations\\?*) file=annotations.json ;;
  *) exit 1 ;;
esac
jq -r "$3" "$file"
""",
        encoding="utf-8",
    )
    gh.chmod(0o755)
    result = subprocess.run(
        ["bash", "--noprofile", "--norc", "-eo", "pipefail", "-c", step["run"]],
        cwd=tmp_path,
        env={
            **os.environ,
            "PATH": f"{tmp_path}{os.pathsep}{os.environ['PATH']}",
            "REPO": "owner/repo",
            "RUN_ID": "42",
            "MAX_TRIES": str(step["env"]["MAX_TRIES"]),
        },
        capture_output=True,
        text=True,
        check=False,
    )
    calls = tmp_path / "calls"
    return result, calls.read_text(encoding="utf-8").splitlines() if calls.exists() else []
