from pathlib import Path

from pq_readiness.libraries import find_libraries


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
