"""Exercise release-step ordering without credentials, network access, or tap writes."""

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
import yaml


@pytest.mark.parametrize(
    ("main_changed", "resources_changed", "resolver_fails", "commit_expected"),
    [(True, False, False, True), (False, True, False, True), (False, False, False, False), (True, True, True, False)],
)
def test_homebrew_update_commits_only_complete_changes(
    tmp_path: Path, main_changed: bool, resources_changed: bool, resolver_fails: bool, commit_expected: bool
) -> None:
    workflow = Path(__file__).resolve().parents[1] / ".github" / "workflows" / "release.yml"
    step = yaml.safe_load(workflow.read_text(encoding="utf-8"))["jobs"]["homebrew"]["steps"][0]
    script = step["run"].replace("/home/linuxbrew/.linuxbrew/bin/brew", '"$TEST_BIN/brew"')
    script = 'TEST_BIN=$(cd "$TEST_BIN" && pwd)\nexport PATH="$TEST_BIN:$PATH"\n' + script
    formula = tmp_path / "formula.rb"
    formula.write_text(
        "class Example < Formula\n"
        f'  url "https://example.invalid/package-{1 if main_changed else 2}.tar.gz"\n'
        '  sha256 "checksum"\n'
        '  resource "dependency" do\n'
        f'    url "https://example.invalid/dependency-{1 if resources_changed else 2}.tar.gz"\n'
        '    sha256 "resource-checksum"\n'
        "  end\n"
        "end\n",
        encoding="utf-8",
        newline="\n",
    )
    commands = {
        "curl": '#!/bin/bash\nprintf "%s\\n" "https://example.invalid/package-2.tar.gz checksum"\n',
        "jq": "#!/bin/bash\ncat\n",
        "brew": """#!/bin/bash
set -euo pipefail
case "$1" in
  shellenv) exit 0 ;;
  --repository)
    test "$2" = FarukValjevac/tap
    printf '%s/tap\\n' "$PWD"
    exit 0 ;;
  trust)
    test "$2" = --formula
    test "$3" = FarukValjevac/tap/pq-readiness
    echo trust >> "$EVENTS"
    exit 0 ;;
esac
test "$1" = update-python-resources
test "$2" = --version=2
test "$3" = --exclude-packages=cryptography
test "$4" = --ignore-main-package-cooldown
test "$5" = FarukValjevac/tap/pq-readiness
grep -q 'package-2.tar.gz' Formula/pq-readiness.rb
echo resources >> "$EVENTS"
if [ "$RESOLVER_FAILS" = 1 ]; then exit 23; fi
sed -i 's/dependency-1.tar.gz/dependency-2.tar.gz/' Formula/pq-readiness.rb
""",
        "git": """#!/bin/bash
set -euo pipefail
while [ "$1" = -c ]; do shift 2; done
case "$1" in
  clone)
    test "${@: -1}" = "$PWD/tap"
    mkdir -p tap/Formula
    cp "$FIXTURE" tap/Formula/pq-readiness.rb ;;
  diff) cmp -s "$FIXTURE" Formula/pq-readiness.rb ;;
  commit)
    test "${@: -1}" = Formula/pq-readiness.rb
    grep -q resources "$EVENTS"
    echo commit >> "$EVENTS" ;;
  pull) echo pull >> "$EVENTS" ;;
  push) echo push >> "$EVENTS" ;;
  *) exit 91 ;;
esac
""",
    }
    test_bin = tmp_path / "bin"
    test_bin.mkdir()
    for name, contents in commands.items():
        executable = test_bin / name
        executable.write_text(contents, encoding="utf-8", newline="\n")
        executable.chmod(0o755)
    events = tmp_path / "events"
    env = {
        **os.environ,
        "TEST_BIN": str(test_bin),
        "FIXTURE": str(formula),
        "EVENTS": str(events),
        "TAG": "v2",
        "PACKAGES_TOKEN": "",
        "RESOLVER_FAILS": str(int(resolver_fails)),
    }
    if sys.platform == "win32":
        git = shutil.which("git")
        assert git is not None
        bash = str(Path(git).resolve().parents[1] / "bin" / "bash.exe")
    else:
        bash = shutil.which("bash") or "/bin/bash"
    result = subprocess.run(
        [bash, "--noprofile", "--norc", "-eo", "pipefail", "-c", script],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == (23 if resolver_fails else 0), result.stderr
    recorded = events.read_text(encoding="utf-8").splitlines()
    assert recorded == (["trust", "resources", "commit", "pull", "push"] if commit_expected else ["trust", "resources"])
    updated = (tmp_path / "tap" / "Formula" / "pq-readiness.rb").read_text(encoding="utf-8")
    assert 'sha256 "resource-checksum"' in updated
