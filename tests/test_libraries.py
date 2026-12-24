import json
from pathlib import Path
from typing import Any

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
        ("npm", "jose", "5.9.6", "upgrade"),
        ("npm", "jose", "6.1.0", "pq-capable"),
        ("npm", "@noble/post-quantum", "0.5.2", "pq-library"),
        ("npm", "node-forge", "1.3.1", "classical-only"),
        ("npm", "elliptic", "6.6.1", "classical-only"),
        ("pypi", "cryptography", "41.0.7", "upgrade"),
        ("pypi", "pyjwt", "2.8.0", "classical-only"),
        ("pypi", "rsa", "?", "classical-only"),
        ("pypi", "PyJWT", "2.10.1", "classical-only"),
        ("pypi", "rsa", "4.9", "classical-only"),
        ("maven", "org.bouncycastle:bcprov-jdk18on", "1.78.1", "upgrade"),
        ("maven", "org.bouncycastle:bcprov-jdk18on", "1.80", "pq-capable"),
        ("maven", "com.nimbusds:nimbus-jose-jwt", "9.47", "classical-only"),
        ("nuget", "System.IdentityModel.Tokens.Jwt", "8.3.0", "upgrade"),
        ("golang", "golang.org/x/crypto", "v0.31.0", "upgrade"),
        ("golang", "github.com/cloudflare/circl", "v1.5.0", "pq-capable"),
        ("golang", "github.com/golang-jwt/jwt/v5", "v5.2.1", "classical-only"),
        ("cargo", "rustls", "0.23.20", "upgrade"),
        ("cargo", "jsonwebtoken", "9.3.0", "classical-only"),
        ("packagist", "firebase/php-jwt", "6.10.1", "classical-only"),
        ("rubygems", "jwt", "2.9.3", "classical-only"),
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
        (
            "Pipfile.lock",
            [
                ("pypi", "cryptography", "41.0.7"),
                ("pypi", "pyjwt", "2.8.0"),
                ("pypi", "pytest", "8.0.0"),
                ("pypi", "rsa", "?"),
            ],
        ),
        ("yarn.lock", [("npm", "@peculiar/webcrypto", "1.5.0"), ("npm", "elliptic", "6.6.1")]),
        ("bun.lock", [("npm", "jose", "6.1.0"), ("npm", "@noble/post-quantum", "0.5.2")]),
        (
            "gradle.lockfile",
            [("maven", "com.nimbusds:nimbus-jose-jwt", "9.47"), ("maven", "org.bouncycastle:bcprov-jdk18on", "1.80")],
        ),
    ],
)
def test_more_lockfile_formats(file: str, expected: list[tuple[str, str, str]]) -> None:
    assert list(_packages(LOCKFILES / file)) == expected


def test_pipenv_matches_uv_status(tmp_path: Path) -> None:
    (tmp_path / "Pipfile.lock").write_bytes((LOCKFILES / "Pipfile.lock").read_bytes())
    uv_root = tmp_path / "uv"
    uv_root.mkdir()
    (uv_root / "uv.lock").write_text('[[package]]\nname = "cryptography"\nversion = "41.0.7"\n')
    [uv_lib] = find_libraries(uv_root)
    pipenv_lib = next(lib for lib in find_libraries(tmp_path) if lib.name == "cryptography")
    assert pipenv_lib.file == "Pipfile.lock"
    assert (pipenv_lib.ecosystem, pipenv_lib.version, pipenv_lib.status) == (
        uv_lib.ecosystem,
        uv_lib.version,
        uv_lib.status,
    )


def test_yarn_berry_and_old_pnpm(tmp_path: Path) -> None:
    (tmp_path / "yarn.lock").write_text(
        '__metadata:\n  version: 8\n\n"jose@npm:^5.9.0":\n  version: 5.9.6\n  resolution: "jose@npm:5.9.6"\n'
    )
    assert list(_packages(tmp_path / "yarn.lock")) == [("npm", "jose", "5.9.6")]
    (tmp_path / "pnpm-lock.yaml").write_text("lockfileVersion: 5.4\npackages:\n  /jose/4.15.9:\n    dev: false\n")
    assert list(_packages(tmp_path / "pnpm-lock.yaml")) == [("npm", "jose", "4.15.9")]


def test_bun_uses_resolved_identity_and_preserves_quoted_punctuation(tmp_path: Path) -> None:
    lockfile = tmp_path / "bun.lock"
    lockfile.write_text(
        '{"packages": {"nested/alias": ["@scope/name@file:folder,]",], "missing": [], "unresolved": ["no-version"],},}'
    )
    assert list(_packages(lockfile)) == [("npm", "@scope/name", "file:folder,]")]


def test_go_sum_is_read_only_without_go_mod(tmp_path: Path) -> None:
    (tmp_path / "go.sum").write_text(
        "golang.org/x/crypto v0.31.0 h1:abc=\ngolang.org/x/crypto v0.31.0/go.mod h1:def=\n"
    )
    assert list(_packages(tmp_path / "go.sum")) == [("golang", "golang.org/x/crypto", "v0.31.0")]
    (tmp_path / "go.mod").write_text("module m\n")
    assert list(_packages(tmp_path / "go.sum")) == []


def test_requirements_extras_and_plain_pins(tmp_path: Path) -> None:
    requirements = tmp_path / "requirements-dev.txt"
    requirements.write_text(
        "cryptography[ssh]==40.0.0\n"
        "name[a,b]==1.0\n"
        "  PyJWT [ crypto, another_extra ] == 2.8.0 ; python_version >= '3.12'\n"
        "rsa==4.9 # unchanged plain pin\n"
        "ignored[extra]>=1.0\n"
        "# commented[extra]==1.0\n"
        "malformed[one,]==1.0\n"
        "unclosed[one==1.0\n"
        "broken[one,\nother]==1.0\n"
    )
    assert list(_packages(requirements)) == [
        ("pypi", "cryptography", "40.0.0"),
        ("pypi", "name", "1.0"),
        ("pypi", "PyJWT", "2.8.0"),
        ("pypi", "rsa", "4.9"),
    ]
    assert {(lib.name, lib.version, lib.file) for lib in find_libraries(tmp_path)} == {
        ("cryptography", "40.0.0", "requirements-dev.txt"),
        ("PyJWT", "2.8.0", "requirements-dev.txt"),
        ("rsa", "4.9", "requirements-dev.txt"),
    }


def test_npm_workspace_and_nested_packages(tmp_path: Path) -> None:
    lockfile = tmp_path / "package-lock.json"
    lockfile.write_text(
        json.dumps(
            {
                "lockfileVersion": 3,
                "packages": {
                    "": {"version": "1.0.0"},
                    "packages/api": {"version": "1.0.0"},
                    "node_modules/api": {"resolved": "packages/api", "link": True},
                    "packages/api/node_modules/jsonwebtoken": {"version": "9.0.0"},
                    "node_modules/app/node_modules/@noble/post-quantum": {"version": "0.4.0"},
                    "fake_node_modules/jose": {"version": "6.1.0"},
                },
            }
        )
    )
    assert list(_packages(lockfile)) == [
        ("npm", "jsonwebtoken", "9.0.0"),
        ("npm", "@noble/post-quantum", "0.4.0"),
    ]
    assert {(lib.name, lib.version) for lib in find_libraries(tmp_path)} == {
        ("jsonwebtoken", "9.0.0"),
        ("@noble/post-quantum", "0.4.0"),
    }


def test_npm_v1_nested_dependencies(tmp_path: Path) -> None:
    lockfile = tmp_path / "package-lock.json"
    lockfile.write_text(
        json.dumps(
            {
                "lockfileVersion": 1,
                "dependencies": {
                    "jsonwebtoken": {"version": "9.0.0"},
                    "app": {
                        "version": "1.0.0",
                        "dependencies": {
                            "jose": {
                                "version": "5.9.6",
                                "dependencies": {
                                    "@noble/post-quantum": {"version": "0.4.0"},
                                },
                            },
                            "metadata": {},
                        },
                    },
                },
            }
        )
    )
    assert list(_packages(lockfile)) == [
        ("npm", "jsonwebtoken", "9.0.0"),
        ("npm", "app", "1.0.0"),
        ("npm", "jose", "5.9.6"),
        ("npm", "@noble/post-quantum", "0.4.0"),
    ]
    assert {(lib.name, lib.version) for lib in find_libraries(tmp_path)} == {
        ("jsonwebtoken", "9.0.0"),
        ("jose", "5.9.6"),
        ("@noble/post-quantum", "0.4.0"),
    }


def test_npm_v2_does_not_read_both_representations(tmp_path: Path) -> None:
    lockfile = tmp_path / "package-lock.json"
    lockfile.write_text(
        json.dumps(
            {
                "lockfileVersion": 2,
                "packages": {"node_modules/jsonwebtoken": {"version": "9.0.0"}},
                "dependencies": {"jsonwebtoken": {"version": "9.0.0"}},
            }
        )
    )
    assert list(_packages(lockfile)) == [("npm", "jsonwebtoken", "9.0.0")]
    [lib] = find_libraries(tmp_path)
    assert (lib.name, lib.version) == ("jsonwebtoken", "9.0.0")


def test_npm_aliases_are_reported_under_the_real_name(tmp_path: Path) -> None:
    lockfile = tmp_path / "package-lock.json"
    packages = {
        "node_modules/jwt-old": {"name": "jsonwebtoken", "version": "9.0.0"},
        "node_modules/app/node_modules/@my/pq": {"name": "@noble/post-quantum", "version": "0.4.0"},
        "node_modules/jose": {"name": "is-odd", "version": "3.0.1"},
    }
    lockfile.write_text(json.dumps({"lockfileVersion": 3, "packages": packages}))
    expected = [("npm", "jsonwebtoken", "9.0.0"), ("npm", "@noble/post-quantum", "0.4.0"), ("npm", "is-odd", "3.0.1")]
    assert list(_packages(lockfile)) == expected
    assert {lib.name for lib in find_libraries(tmp_path)} == {"jsonwebtoken", "@noble/post-quantum"}


def test_npm_v1_aliases_are_reported_under_the_real_name(tmp_path: Path) -> None:
    lockfile = tmp_path / "package-lock.json"
    nested = {"@my/pq": {"version": "npm:@noble/post-quantum@0.4.0"}}
    dependencies = {
        "jwt-old": {"version": "npm:jsonwebtoken@9.0.0", "dependencies": nested},
        "jose": {"version": "npm:is-odd@3.0.1"},
    }
    lockfile.write_text(json.dumps({"lockfileVersion": 1, "dependencies": dependencies}))
    expected = [("npm", "jsonwebtoken", "9.0.0"), ("npm", "@noble/post-quantum", "0.4.0"), ("npm", "is-odd", "3.0.1")]
    assert list(_packages(lockfile)) == expected
    assert {lib.name for lib in find_libraries(tmp_path)} == {"jsonwebtoken", "@noble/post-quantum"}


@pytest.mark.parametrize(
    ("entry", "expected"),
    [
        ('jwt-old@npm:jsonwebtoken@^9.0.0:\n  version "9.0.3"\n', ("jsonwebtoken", "9.0.3")),
        ('"@my/pq@npm:@noble/post-quantum@0.4.0":\n  version "0.4.0"\n', ("@noble/post-quantum", "0.4.0")),
        ('"jose@npm:is-odd@3.0.1":\n  version "3.0.1"\n', ("is-odd", "3.0.1")),
        # Yarn v1 allows an alias without a range
        ('"jwt-old@npm:jsonwebtoken":\n  version "9.0.3"\n', ("jsonwebtoken", "9.0.3")),
        ('"@my/pq@npm:@noble/post-quantum":\n  version "0.4.0"\n', ("@noble/post-quantum", "0.4.0")),
        # Berry
        ('"jwt-old@npm:jsonwebtoken@^9.0.0":\n  version: 9.0.3\n', ("jsonwebtoken", "9.0.3")),
        ('"@my/pq@npm:@noble/post-quantum@0.4.0":\n  version: 0.4.0\n', ("@noble/post-quantum", "0.4.0")),
        ('"jose@npm:is-odd@3.0.1":\n  version: 3.0.1\n', ("is-odd", "3.0.1")),
        # no aliases: Berry writes `npm:` before every range or tag
        ('"jose@npm:^5.0.0":\n  version: 5.9.6\n', ("jose", "5.9.6")),
        ('"jose@npm:latest":\n  version: 6.1.0\n', ("jose", "6.1.0")),
    ],
)
def test_yarn_aliases_are_reported_under_the_real_name(tmp_path: Path, entry: str, expected: tuple[str, str]) -> None:
    (tmp_path / "yarn.lock").write_text(entry)
    assert list(_packages(tmp_path / "yarn.lock")) == [("npm", *expected)]


@pytest.mark.parametrize(
    "text",
    [
        '{"packages": ' + "[" * 200_000 + "]" * 200_000 + "}",
        '{"dependencies": ' + '{"a": {"version": "1.0.0", "dependencies": ' * 3_000 + "{}" + "}}" * 3_000 + "}",
    ],
    ids=["json", "v1 dependency tree"],
)
def test_too_deeply_nested_lockfile_is_skipped(tmp_path: Path, text: str) -> None:
    (tmp_path / "package-lock.json").write_text(text)
    (tmp_path / "requirements.txt").write_text("pyjwt==2.8.0\n")
    assert [lib.name for lib in find_libraries(tmp_path)] == ["pyjwt"]


def test_broken_lockfiles_are_skipped(tmp_path: Path) -> None:
    (tmp_path / "pnpm-lock.yaml").write_text("packages: [unclosed")
    (tmp_path / "bun.lock").write_text('{"packages": {"jose": ["jose@6.1.0",')
    (tmp_path / "bun.lockb").write_bytes(b'{"packages":{"jose":["jose@6.1.0"]}}')
    (tmp_path / "Pipfile.lock").write_text('{"default": {"cryptography":')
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


@pytest.mark.parametrize(
    ("ecosystem", "name", "old", "new"),
    [
        ("npm", "jose", "6.0.11", "6.1.0"),
        ("pypi", "cryptography", "47.0.0", "48.0.0"),
        ("maven", "org.bouncycastle:bcprov-jdk18on", "1.78.1", "1.79"),
        ("nuget", "BouncyCastle.Cryptography", "2.4.0", "2.5.0"),
        ("golang", "golang.org/x/crypto", "v0.37.0", "v0.38.0"),
        ("cargo", "rustls", "0.23.26", "0.23.27"),
    ],
)
def test_pq_since_per_ecosystem(ecosystem: str, name: str, old: str, new: str) -> None:
    from pq_readiness.libraries import _version_tuple, known

    info = known()[ecosystem][name.lower()]
    assert info["status"] == "pq-since" and info["source"].startswith("https://")
    assert _version_tuple(old) < _version_tuple(info["version"]) <= _version_tuple(new)


def test_every_entry_has_a_source_and_the_loader_rejects_gaps() -> None:
    from datetime import date

    from pq_readiness.libraries import CatalogueError, _catalogue, reviewed, validate

    assert all(
        info["source"].startswith("https://") for libs in validate(_catalogue()).values() for info in libs.values()
    )
    assert isinstance(reviewed(), date)
    good = {"status": "classical-only", "note": "n", "source": "https://example.org"}
    cases: list[tuple[dict[str, Any], str]] = [
        ({"libraries": {}}, "reviewed"),
        ({"reviewed": date(2026, 1, 1), "libraries": {"npm": {"x": {**good, "status": "maybe"}}}}, "status"),
        ({"reviewed": date(2026, 1, 1), "libraries": {"npm": {"x": {**good, "source": ""}}}}, "source"),
        ({"reviewed": date(2026, 1, 1), "libraries": {"npm": {"x": {**good, "status": "pq-since"}}}}, "version"),
    ]
    for broken, message in cases:
        with pytest.raises(CatalogueError, match=message):
            validate(broken)


def test_found_libraries_carry_their_source() -> None:
    lib = next(lib for lib in find_libraries(LOCKFILES) if lib.name == "jose" and lib.version == "5.9.6")
    assert lib.source == "https://github.com/panva/jose/releases/tag/v6.1.0" and "(upgrade to 6.1.0+)" in lib.note
