"""Runtime versions: one positive (upgrade) and one negative (ready) case per detection."""

from pathlib import Path

import pytest

from pq_readiness.runtimes import Runtime, find_runtimes, table


def found(tmp_path: Path, name: str, text: str) -> list[tuple[str, str, str, str]]:
    path = tmp_path / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    return [(r.name, r.version, r.status, r.target) for r in find_runtimes(tmp_path)]


CASES = [
    # (file, old content, (runtime, version), new content, (runtime, version))
    ("go.mod", "module m\n\ngo 1.23.4\n", ("go", "1.23.4"), "module m\n\ngo 1.24.0\n", ("go", "1.24.0")),
    ("go.mod", "module m\ngo 1.22\n", ("go", "1.22"), "module m\ngo 1.23\ntoolchain go1.24.2\n", ("go", "1.24.2")),
    (".nvmrc", "v22.11.0\n", ("node", "22.11.0"), "24.7.0\n", ("node", "24.7.0")),
    (".node-version", "20\n", ("node", "20"), "25\n", ("node", "25")),
    (
        "package.json",
        '{"engines": {"node": ">=18"}}',
        ("node", "18"),
        '{"engines": {"node": ">=24.7"}}',
        ("node", "24.7"),
    ),
    (".java-version", "21\n", ("java", "21"), "25\n", ("java", "25")),
    (".sdkmanrc", "java=17.0.9-tem\n", ("java", "17.0.9"), "java=24.0.1-tem\n", ("java", "24.0.1")),
    (
        "pom.xml",
        "<properties><maven.compiler.release>21</maven.compiler.release></properties>",
        ("java", "21"),
        "<properties><java.version>25</java.version></properties>",
        ("java", "25"),
    ),
    (
        "pom.xml",
        "<maven.compiler.source>1.8</maven.compiler.source>",
        ("java", "1.8"),
        "<release>24</release>",
        ("java", "24"),
    ),
    (
        "build.gradle.kts",
        "java { toolchain { languageVersion = JavaLanguageVersion.of(17) } }",
        ("java", "17"),
        "kotlin { jvmToolchain(25) }",
        ("java", "25"),
    ),
    (
        "build.gradle",
        "sourceCompatibility = JavaVersion.VERSION_11",
        ("java", "11"),
        "sourceCompatibility = '24'",
        ("java", "24"),
    ),
    (
        "App.csproj",
        "<PropertyGroup><TargetFramework>net8.0</TargetFramework></PropertyGroup>",
        ("dotnet", "8.0"),
        "<PropertyGroup><TargetFramework>net10.0</TargetFramework></PropertyGroup>",
        ("dotnet", "10.0"),
    ),
    (
        "Legacy.csproj",
        "<TargetFramework>net48</TargetFramework>",
        ("dotnet", "net48"),
        "<TargetFramework>netstandard2.0</TargetFramework>",
        None,
    ),
    (
        "global.json",
        '{"sdk": {"version": "9.0.100"}}',
        ("dotnet", "9.0"),
        '{"sdk": {"version": "10.0.100"}}',
        ("dotnet", "10.0"),
    ),
    (".tool-versions", "golang 1.23.4\n", ("go", "1.23.4"), "nodejs 24.8.0\n", ("node", "24.8.0")),
    ("Dockerfile", "FROM golang:1.23-alpine AS build\n", ("go", "1.23"), "FROM golang:1.25-alpine\n", ("go", "1.25")),
    (
        "Dockerfile",
        "FROM node:22-slim\n",
        ("node", "22"),
        "FROM --platform=linux/amd64 node:24.7.0\n",
        ("node", "24.7.0"),
    ),
    ("Dockerfile", "FROM eclipse-temurin:21-jre\n", ("java", "21"), "FROM amazoncorretto:25\n", ("java", "25")),
    (
        "Dockerfile",
        "FROM mcr.microsoft.com/dotnet/aspnet:8.0\n",
        ("dotnet", "8.0"),
        "FROM mcr.microsoft.com/dotnet/sdk:10.0 AS build\n",
        ("dotnet", "10.0"),
    ),
    (
        "Dockerfile",
        "RUN curl -O https://www.openssl.org/source/openssl-3.0.13.tar.gz\n",
        ("openssl", "3.0.13"),
        "ARG OPENSSL_VERSION=3.5.1\n",
        ("openssl", "3.5.1"),
    ),
]


@pytest.mark.parametrize(("file", "old", "old_found", "new", "new_found"), CASES)
def test_detection(
    tmp_path: Path,
    file: str,
    old: str,
    old_found: tuple[str, str],
    new: str,
    new_found: tuple[str, str] | None,
) -> None:
    runtime, version = old_found
    target = str(table()[runtime]["version"])
    assert found(tmp_path / "old", file, old) == [(runtime, version, "upgrade", target)]
    expected = [] if new_found is None else [(*new_found, "ready", str(table()[new_found[0]]["version"]))]
    assert found(tmp_path / "new", file, new) == expected


def test_images_that_do_not_name_a_version_are_ignored(tmp_path: Path) -> None:
    text = "FROM golang:alpine\nFROM node:lts\nFROM maven:3.9-eclipse-temurin-21\nFROM nginx:1.27\n"
    assert found(tmp_path, "Dockerfile", text) == []


def test_every_runtime_has_a_source_and_target() -> None:
    assert set(table()) == {"go", "node", "java", "dotnet", "openssl"}
    ids = {name: Runtime(name, "1", "f", "ready", "1", "n", "s").id for name in table()}
    assert ids == {"go": "go", "node": "nodejs", "java": "java", "dotnet": "dotnet", "openssl": "openssl"}
    assert all(info["source"].startswith("https://") and info["version"] and info["note"] for info in table().values())


def test_broken_files_do_not_stop_the_scan(tmp_path: Path) -> None:
    (tmp_path / "package.json").write_text("{not json")
    (tmp_path / "global.json").write_text("[]")
    assert found(tmp_path, ".nvmrc", "20\n") == [("node", "20", "upgrade", "24.7.0")]


def test_needs_action_and_label(tmp_path: Path) -> None:
    (tmp_path / ".nvmrc").write_text("20\n")
    [runtime] = find_runtimes(tmp_path)
    assert (
        runtime.needs_action and runtime.label == "Node.js" and runtime.source.startswith("https://github.com/nodejs")
    )
