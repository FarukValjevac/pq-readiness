from pathlib import Path
from typing import Never

import pytest

from pq_readiness import __version__
from pq_readiness.cli import build_parser, main


def test_help_lists_both_commands(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as exit_info:
        main(["--help"])
    assert exit_info.value.code == 0
    out = capsys.readouterr().out
    assert "domain" in out and "repo" in out


def test_version(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit):
        main(["--version"])
    assert __version__ in capsys.readouterr().out


def test_domain_needs_a_host(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["domain"]) == 2  # a host on the command line or in --hosts-file
    assert "at least one HOST" in capsys.readouterr().err


def test_repo_defaults_to_current_folder() -> None:
    assert build_parser().parse_args(["repo"]).path == Path(".")


def test_repo_command(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    rules = tmp_path / "r.yaml"
    rules.write_text(
        "- {id: rsa, title: RSA key, algorithm: RSA, category: key, severity: high, patterns: [RSA], fix: x}"
    )
    (tmp_path / "a.py").write_text("RSA.generate()")
    assert main(["repo", str(tmp_path), "--rules", str(rules)]) == 1
    out = capsys.readouterr().out
    assert (
        "  a.py:1  [high] RSA key (RSA, hard-coded)" in out
        and "2. Long-lived keys" in out
        and "fix: x" in out
        and "finding(s) in code" in out
        and "deadline:" in out
        and "verified on " in out
    )


def test_repo_lists_a_malformed_jwk_and_finishes(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    (tmp_path / "a.py").write_text('jwt.encode(p, k, algorithm="RS256")')
    (tmp_path / "key.json").write_text('{"kty": "RSA", "n": "abcde", "e": "AQAB"}')
    assert main(["repo", str(tmp_path)]) == 1
    out = capsys.readouterr().out
    assert "a.py:1" in out
    assert any("key.json" in line and "public key  unknown unreadable" in line for line in out.splitlines())


def test_repo_writes_cbom(tmp_path: Path) -> None:
    import json

    (tmp_path / "a.py").write_text('jwt.encode(p, k, algorithm="RS256")')
    out = tmp_path / "cbom.json"
    main(["repo", str(tmp_path), "--cbom", str(out)])
    assert json.loads(out.read_text())["components"][0]["name"] == "RSA"


def test_baseline_flow(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    app = tmp_path / "app"
    app.mkdir()
    (app / "a.py").write_text('jwt.encode(p, k, algorithm="RS256")\n')
    base = tmp_path / "b.json"
    assert main(["repo", str(app), "--write-baseline", str(base)]) == 0
    assert main(["repo", str(app), "--baseline", str(base)]) == 0
    (app / "b.py").write_text('jwt.encode(p, k, algorithm="ES256")\n')
    assert main(["repo", str(app), "--baseline", str(base)]) == 1
    assert "NEW  b.py:1  JWT signed with ECDSA" in capsys.readouterr().out


@pytest.mark.parametrize(
    ("flag", "content"),
    [
        ("--baseline", None),
        ("--baseline", b"["),
        ("--baseline", b"[]"),
        ("--baseline", b"{}"),
        ("--baseline", b'{"fingerprints": "not-a-list"}'),
        ("--baseline", b'{"fingerprints": [1]}'),
        ("--baseline", b"\xff"),
        ("--rules", None),
        ("--rules", b"- [unclosed"),
        ("--rules", b"not: a list"),
        ("--rules", b"{}"),
        ("--rules", b"false"),
        ("--rules", b"- {id: invalid, title: x, algorithm: x, category: key, severity: high, patterns: 1, fix: x}"),
        ("--rules", b"- {id: bad}"),
        ("--rules", b"\xff"),
    ],
)
def test_invalid_config_fails_before_scan(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
    flag: str,
    content: bytes | None,
) -> None:
    def no_scan(*args: object, **kwargs: object) -> Never:
        pytest.fail("invalid configuration must not start the scan")

    monkeypatch.setattr("pq_readiness.cli.scan", no_scan)
    config = tmp_path / ("bad.json" if flag == "--baseline" else "bad.yaml")
    if content is not None:
        config.write_bytes(content)
    out = tmp_path / "out"
    assert main(["repo", str(tmp_path), flag, str(config), "--out", str(out), "--sarif"]) == 2
    captured = capsys.readouterr()
    assert captured.out == ""
    assert len(captured.err.splitlines()) == 1
    assert str(config) in captured.err
    assert not out.exists()


def test_plain_run_keeps_git_clean(tmp_path: Path) -> None:
    import subprocess

    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    (tmp_path / "a.py").write_text('jwt.encode(p, k, algorithm="RS256")\n')
    main(["repo", ".", "--cbom", "--sarif"])
    assert sorted(p.name for p in (tmp_path / "reports").iterdir()) == [
        ".gitignore",
        f"{tmp_path.name}-report.md",
        f"{tmp_path.name}.cbom.json",
        f"{tmp_path.name}.sarif",
    ]
    status = subprocess.run(["git", "status", "--porcelain"], cwd=tmp_path, capture_output=True, text=True).stdout
    assert "reports" not in status


def test_version_comes_from_pyproject() -> None:
    import tomllib

    from pq_readiness import __version__

    pyproject = Path(__file__).parent.parent / "pyproject.toml"
    assert __version__ == tomllib.loads(pyproject.read_text())["project"]["version"]


def test_release_please_writes_every_copy_of_the_version() -> None:
    """pyproject.toml, uv.lock and release-please's manifest change together in the release pull request (D27)."""
    import json
    import tomllib

    root = Path(__file__).parent.parent
    manifest = root / ".release-please-manifest.json"
    if not manifest.exists():  # the sdist has no release-please files
        pytest.skip("no release-please manifest")
    version = tomllib.loads((root / "pyproject.toml").read_text())["project"]["version"]
    lock = tomllib.loads((root / "uv.lock").read_text())
    locked = next(p["version"] for p in lock["package"] if p["name"] == "pq-readiness")
    assert json.loads(manifest.read_text())["."] == version == locked
