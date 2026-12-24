import io
from pathlib import Path
from typing import Never
from urllib.error import URLError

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


@pytest.mark.parametrize("kty", ["EC", "OKP", "AKP"])
@pytest.mark.parametrize("name", [r"\ud800", r"ML-DSA\u001b[31m", r"ML-DSA\nInjected", "ML-DSA" * 2000])
def test_repo_keeps_an_unusable_jwk_name_out_of_every_output(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], kty: str, name: str
) -> None:
    app = tmp_path / "app"
    app.mkdir()
    bad = f'{{"kty": "{kty}", "crv": "{name}", "alg": "{name}", "d": "made-up"}}'
    (app / "jwks.json").write_text(f'{{"keys": [{bad}, {{"kty": "EC", "crv": "P-256"}}]}}')
    out = tmp_path / "out"
    assert main(["repo", str(app), "--out", str(out), "--cbom", "--sarif", "--json"]) == 1
    terminal = capsys.readouterr().out
    listed = [" ".join(line.split()) for line in terminal.splitlines()]
    assert "jwks.json private key unknown unreadable LEAK" in listed and "jwks.json public key ECDSA P-256" in listed
    written = [path.read_text() for path in out.iterdir() if path.name != ".gitignore"]
    assert len(written) == 4
    for text in [terminal, *written]:
        assert "ML-DSA" * 2 not in text and "Injected" not in text
        assert not any(sign in text for sign in ("\ud800", "\x1b", r"\ud800", r"\u001b"))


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


SAMPLE_APP = Path(__file__).parent / "fixtures" / "sample-app"


@pytest.mark.parametrize(
    ("answer", "reason"),
    [
        (b'{"error": {"message": "ANSWER-TEXT"}}', "the model's answer has no text message"),
        (b'{"choices": [], "id": "ANSWER-TEXT"}', "the model's answer has no text message"),
        (
            b'{"choices": [{"message": {"content": null, "refusal": "ANSWER-TEXT"}}]}',
            "the model's answer has no text message",
        ),
        (b'["ANSWER-TEXT"]', "the model's answer has no text message"),
        (b"<html>\nANSWER-TEXT\n</html>", "the model's answer is not JSON"),
        (b'{"choices": "ANSWER-TEXT \xff"}', "the model's answer is not JSON"),
        (b"[" * 200_000, "the model's answer is not JSON"),
        (b'{"choices": [{"message": {"content": " \\n"}}]}', "the model's answer has no text message"),
    ],
    ids=[
        "no choices",
        "empty choices",
        "null content",
        "not an object",
        "not JSON",
        "not UTF-8",
        "nested too deeply",
        "blank content",
    ],
)
def test_unexpected_plan_answer_does_not_stop_the_run(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch, answer: bytes, reason: str
) -> None:
    monkeypatch.setattr("urllib.request.urlopen", lambda *args, **kwargs: io.BytesIO(answer))
    base, plan_file = tmp_path / "b.json", tmp_path / "plan.md"
    main(["repo", str(SAMPLE_APP), "--write-baseline", str(base)])
    capsys.readouterr()

    assert main(["repo", str(SAMPLE_APP), "--plan", str(plan_file)]) == 1
    without_baseline = capsys.readouterr()
    assert main(["repo", str(SAMPLE_APP), "--plan", str(plan_file), "--baseline", str(base)]) == 0
    with_baseline = capsys.readouterr()

    message = f"Migration plan failed: {reason}. Check PQ_LLM_BASE_URL and PQ_LLM_MODEL.\n"
    assert without_baseline.err == with_baseline.err == message
    assert "finding(s) in code" in without_baseline.out
    assert "0 new item(s) compared with the baseline" in with_baseline.out
    assert not plan_file.exists()


class FakeSocket(io.BytesIO):
    """A connection that takes any request and answers with fixed bytes."""

    def setsockopt(self, *args: object) -> None: ...

    def sendall(self, data: bytes) -> None: ...

    def makefile(self, mode: str) -> io.BytesIO:
        return io.BytesIO(self.getvalue())


@pytest.mark.parametrize(
    ("raw", "message"),
    [
        (
            b'HTTP/1.1 200 OK\r\nContent-Length: 500\r\n\r\n{"choices": "ANSWER-TEXT',
            "no valid HTTP answer from the model endpoint. Check PQ_LLM_BASE_URL and PQ_LLM_MODEL.",
        ),
        (
            b"ANSWER-TEXT\r\n",
            "no valid HTTP answer from the model endpoint. Check PQ_LLM_BASE_URL and PQ_LLM_MODEL.",
        ),
        (
            b"",
            "Remote end closed connection without response. Is the model endpoint running? See PQ_LLM_BASE_URL.",
        ),
    ],
    ids=["breaks off", "not HTTP", "closed without an answer"],
)
def test_broken_plan_connection_does_not_stop_the_run(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch, raw: bytes, message: str
) -> None:
    monkeypatch.setenv("PQ_LLM_BASE_URL", "http://localhost:11434/v1")
    monkeypatch.setattr("socket.create_connection", lambda *args, **kwargs: FakeSocket(raw))
    plan_file = tmp_path / "plan.md"
    assert main(["repo", str(SAMPLE_APP), "--plan", str(plan_file)]) == 1
    output = capsys.readouterr()
    assert output.err == f"Migration plan failed: {message}\n"
    assert "finding(s) in code" in output.out
    assert not plan_file.exists()


def test_plan_with_a_lone_surrogate_is_written(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    answer = b'{"choices": [{"message": {"content": "1. Replace \\ud800 it"}}]}'
    monkeypatch.setattr("urllib.request.urlopen", lambda *args, **kwargs: io.BytesIO(answer))
    plan_file = tmp_path / "plan.md"
    assert main(["repo", str(SAMPLE_APP), "--plan", str(plan_file)]) == 1
    assert plan_file.read_text(encoding="utf-8").startswith("1. Replace ? it\n")


def test_unreachable_plan_endpoint_does_not_stop_the_run(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    def unreachable(*args: object, **kwargs: object) -> Never:
        raise URLError("connection refused")

    monkeypatch.setattr("urllib.request.urlopen", unreachable)
    plan_file = tmp_path / "plan.md"
    assert main(["repo", str(SAMPLE_APP), "--plan", str(plan_file)]) == 1
    assert capsys.readouterr().err == (
        "Migration plan failed: <urlopen error connection refused>. "
        "Is the model endpoint running? See PQ_LLM_BASE_URL.\n"
    )
    assert not plan_file.exists()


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


@pytest.mark.parametrize("name", ["package.json", "package-lock.json"])
@pytest.mark.parametrize("content", ["5", "[" * 200_000 + "]" * 200_000], ids=["not an object", "too deep"])
def test_repo_skips_an_unusable_package_file(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], name: str, content: str
) -> None:
    (tmp_path / name).write_text(content)
    (tmp_path / "requirements.txt").write_text("rsa==4.9\n")
    assert main(["repo", str(tmp_path)]) == 1
    assert "1 of 1 crypto librar(ies) need action" in capsys.readouterr().out
