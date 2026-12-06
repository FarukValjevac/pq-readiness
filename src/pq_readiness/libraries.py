"""Find known crypto libraries in lockfiles and report their post-quantum status."""

from __future__ import annotations

import json
import re
import tomllib
from collections.abc import Iterator
from dataclasses import dataclass
from importlib import resources
from pathlib import Path

import yaml

from .scanner import files


@dataclass(frozen=True)
class Library:
    ecosystem: str
    name: str
    version: str
    file: str
    status: str  # classical-only | upgrade | pq-capable | pq-library
    note: str

    @property
    def needs_action(self) -> bool:
        return self.status in ("classical-only", "upgrade")


def known() -> dict[str, dict[str, dict[str, str]]]:
    data = yaml.safe_load(resources.files("pq_readiness").joinpath("libraries.yaml").read_text())
    return {eco: {name.lower(): info for name, info in libs.items()} for eco, libs in data.items()}


def _version_tuple(version: str) -> tuple[int, ...]:
    return tuple(int(n) for n in re.findall(r"\d+", version)[:4])


def _packages(path: Path) -> Iterator[tuple[str, str, str]]:
    """(ecosystem, name, version) from one lockfile."""
    name, text = path.name, path.read_text(errors="replace")
    if name == "package-lock.json":
        for key, info in json.loads(text).get("packages", {}).items():
            if key.startswith("node_modules/") and isinstance(info, dict) and "version" in info:
                yield "npm", key.rsplit("node_modules/", 1)[1], str(info["version"])
    elif name in ("uv.lock", "poetry.lock"):
        for package in tomllib.loads(text).get("package", []):
            yield "pypi", str(package.get("name", "")), str(package.get("version", ""))
    elif re.fullmatch(r"requirements.*\.txt", name):
        for match in re.finditer(r"^\s*([A-Za-z0-9_.\-]+)\s*==\s*([^\s;#]+)", text, re.M):
            yield "pypi", match[1], match[2]
    elif name == "pom.xml":
        for dep in re.findall(r"<dependency>(.*?)</dependency>", text, re.S):
            group, artifact = (
                re.search(r"<groupId>(.*?)</groupId>", dep),
                re.search(r"<artifactId>(.*?)</artifactId>", dep),
            )
            version = re.search(r"<version>(.*?)</version>", dep)
            if group and artifact:
                yield "maven", f"{group[1].strip()}:{artifact[1].strip()}", version[1].strip() if version else "?"
    elif name == "packages.lock.json":
        for framework in json.loads(text).get("dependencies", {}).values():
            for package, info in framework.items():
                yield "nuget", package, str(info.get("resolved", "?"))
    elif name == "go.mod":
        yield from _go_mod(text)
    elif name == "go.sum" and not (path.parent / "go.mod").exists():
        for module, version in sorted(set(re.findall(r"^(\S+) (v[^\s/]+)(?:/go\.mod)? h1:", text, re.M))):
            yield "golang", module, version
    elif name == "Cargo.lock":
        for package in tomllib.loads(text).get("package", []):
            yield "cargo", str(package.get("name", "")), str(package.get("version", ""))
    elif name == "pnpm-lock.yaml":
        yield from _pnpm(text)
    elif name == "yarn.lock":
        yield from _yarn(text)
    elif name == "gradle.lockfile":
        for match in re.finditer(r"^([\w.\-]+):([\w.\-]+):([^=\s]+)=", text, re.M):
            yield "maven", f"{match[1]}:{match[2]}", match[3]


def _go_mod(text: str) -> Iterator[tuple[str, str, str]]:
    """Modules from `require` lines and blocks; replace and exclude directives are ignored."""
    block = False
    for line in text.splitlines():
        line = line.split("//", 1)[0].strip()
        if line.startswith("require ("):
            block = True
            continue
        if block and line == ")":
            block = False
            continue
        if line.startswith("require "):
            line = line.removeprefix("require ").strip()
        elif not block:
            continue
        parts = line.split()
        if len(parts) == 2 and parts[1].startswith("v"):
            yield "golang", parts[0], parts[1]


def _split_spec(spec: str) -> tuple[str, str]:
    """`@scope/name@1.2.3` or `name@npm:^1.2` → (name, rest)."""
    at = spec.find("@", 1)
    return (spec[:at], spec[at + 1 :]) if at > 0 else (spec, "")


def _pnpm(text: str) -> Iterator[tuple[str, str, str]]:
    packages = (yaml.safe_load(text) or {}).get("packages") or {}
    for key in packages:
        spec = re.sub(r"\(.*\)$", "", str(key).strip("'\"").removeprefix("/"))  # drop peer-dependency suffixes
        name, version = _split_spec(spec)
        if not version and "/" in spec:  # pnpm v5: /name/1.2.3 and /@scope/name/1.2.3
            name, _, version = spec.rpartition("/")
        if name and version:
            yield "npm", name, version.split("_", 1)[0]


def _yarn(text: str) -> Iterator[tuple[str, str, str]]:
    """Yarn v1 (`version "1.2.3"`) and Berry (`version: 1.2.3`) lockfiles."""
    for header, body in re.findall(r'^("?[^\s#][^\n]*):\n((?:[ \t]+[^\n]*\n?)+)', text, re.M):
        first = header.split(",")[0].strip().strip('"')
        version = re.search(r'^\s+version:?\s+"?([^"\s]+)"?', body, re.M)
        name, _ = _split_spec(first)
        if version and name and not name.startswith("__"):
            yield "npm", name, version[1]


def find_libraries(root: Path) -> list[Library]:
    catalogue = known()
    found: dict[tuple[str, str, str], Library] = {}
    for path in files(root):
        try:
            packages = list(_packages(path))
        except ValueError, tomllib.TOMLDecodeError, yaml.YAMLError, AttributeError:
            continue  # not a lockfile we can read; the rest of the scan continues
        for ecosystem, name, version in packages:
            info = catalogue.get(ecosystem, {}).get(name.lower())
            if not info:
                continue
            status = info["status"]
            if status == "pq-since":
                status = "pq-capable" if _version_tuple(version) >= _version_tuple(info["version"]) else "upgrade"
            note = info["note"] + (f" (upgrade to {info['version']}+)" if status == "upgrade" else "")
            library = Library(ecosystem, name, version, path.relative_to(root).as_posix(), status, note)
            found.setdefault((ecosystem, name, version), library)
    return sorted(found.values(), key=lambda lib: (lib.ecosystem, lib.name))
