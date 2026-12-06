from pathlib import Path

import pytest

from pq_readiness.libraries import _packages, find_libraries


def test_lockfiles() -> None:
    libs = {
        (lib.ecosystem, lib.name, lib.version, lib.status)
        for lib in find_libraries(Path(__file__).parent / "fixtures" / "lockfiles")
    }
    assert libs == {
        ("npm", "jsonwebtoken", "9.0.2", "classical-only"),
        ("npm", "@noble/post-quantum", "0.4.0", "pq-library"),
        ("pypi", "PyJWT", "2.10.1", "classical-only"),
        ("pypi", "rsa", "4.9", "classical-only"),
        ("maven", "org.bouncycastle:bcprov-jdk18on", "1.78.1", "upgrade"),
        ("nuget", "System.IdentityModel.Tokens.Jwt", "8.3.0", "classical-only"),
        # from pnpm-lock.yaml, yarn.lock and gradle.lockfile
        ("npm", "jose", "5.9.6", "classical-only"),
        ("npm", "node-forge", "1.3.1", "classical-only"),
        ("npm", "elliptic", "6.6.1", "classical-only"),
        ("maven", "com.nimbusds:nimbus-jose-jwt", "9.47", "classical-only"),
        ("maven", "org.bouncycastle:bcprov-jdk18on", "1.80", "pq-capable"),
    }


def test_new_enough_version_is_pq_capable(tmp_path: Path) -> None:
    (tmp_path / "pom.xml").write_text(
        "<dependency><groupId>org.bouncycastle</groupId><artifactId>bcprov-jdk18on</artifactId><version>1.80</version></dependency>"
    )
    [lib] = find_libraries(tmp_path)
    assert lib.status == "pq-capable" and not lib.needs_action


def test_notes_with_commas_are_kept_whole() -> None:
    from pq_readiness.libraries import known

    assert known()["npm"]["@noble/post-quantum"]["note"] == "ML-KEM, ML-DSA and SLH-DSA in JavaScript"


LOCKFILES = Path(__file__).parent / "fixtures" / "lockfiles"


@pytest.mark.parametrize(
    ("file", "expected"),
    [
        (
            "go.mod",
            [
                ("golang", "github.com/golang-jwt/jwt/v5", "v5.2.1"),
                ("golang", "golang.org/x/crypto", "v0.31.0"),
                ("golang", "github.com/cloudflare/circl", "v1.5.0"),
            ],
        ),
        (
            "Cargo.lock",
            [("cargo", "app", "0.1.0"), ("cargo", "rustls", "0.23.20"), ("cargo", "jsonwebtoken", "9.3.0")],
        ),
        (
            "pnpm-lock.yaml",
            [("npm", "jose", "5.9.6"), ("npm", "@noble/hashes", "1.6.1"), ("npm", "node-forge", "1.3.1")],
        ),
        ("yarn.lock", [("npm", "@peculiar/webcrypto", "1.5.0"), ("npm", "elliptic", "6.6.1")]),
        (
            "gradle.lockfile",
            [("maven", "com.nimbusds:nimbus-jose-jwt", "9.47"), ("maven", "org.bouncycastle:bcprov-jdk18on", "1.80")],
        ),
    ],
)
def test_more_lockfile_formats(file: str, expected: list[tuple[str, str, str]]) -> None:
    assert list(_packages(LOCKFILES / file)) == expected


def test_yarn_berry_and_old_pnpm(tmp_path: Path) -> None:
    (tmp_path / "yarn.lock").write_text(
        '__metadata:\n  version: 8\n\n"jose@npm:^5.9.0":\n  version: 5.9.6\n  resolution: "jose@npm:5.9.6"\n'
    )
    assert list(_packages(tmp_path / "yarn.lock")) == [("npm", "jose", "5.9.6")]
    (tmp_path / "pnpm-lock.yaml").write_text("lockfileVersion: 5.4\npackages:\n  /jose/4.15.9:\n    dev: false\n")
    assert list(_packages(tmp_path / "pnpm-lock.yaml")) == [("npm", "jose", "4.15.9")]


def test_go_sum_is_read_only_without_go_mod(tmp_path: Path) -> None:
    (tmp_path / "go.sum").write_text(
        "golang.org/x/crypto v0.31.0 h1:abc=\ngolang.org/x/crypto v0.31.0/go.mod h1:def=\n"
    )
    assert list(_packages(tmp_path / "go.sum")) == [("golang", "golang.org/x/crypto", "v0.31.0")]
    (tmp_path / "go.mod").write_text("module m\n")
    assert list(_packages(tmp_path / "go.sum")) == []


def test_broken_lockfiles_are_skipped(tmp_path: Path) -> None:
    (tmp_path / "pnpm-lock.yaml").write_text("packages: [unclosed")
    (tmp_path / "Cargo.lock").write_text("[[package]\n")
    (tmp_path / "package-lock.json").write_text('{"packages": {"node_modules/jsonwebtoken": {"version": "9.0.2"}}}')
    assert [lib.name for lib in find_libraries(tmp_path)] == ["jsonwebtoken"]


def test_purls_for_new_ecosystems() -> None:
    from pq_readiness.cbom import _library
    from pq_readiness.libraries import Library

    def purl(ecosystem: str, name: str, version: str) -> str:
        return str(_library(Library(ecosystem, name, version, "f", "classical-only", "n"))["purl"])

    assert purl("golang", "golang.org/x/crypto", "v0.31.0") == "pkg:golang/golang.org/x/crypto@v0.31.0"
    assert purl("cargo", "rustls", "0.23.20") == "pkg:cargo/rustls@0.23.20"
    assert purl("npm", "@noble/post-quantum", "0.4.0") == "pkg:npm/%40noble/post-quantum@0.4.0"
