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


def find_libraries(root: Path) -> list[Library]:
    catalogue = known()
    found: dict[tuple[str, str, str], Library] = {}
    for path in files(root):
        try:
            packages = list(_packages(path))
        except ValueError, tomllib.TOMLDecodeError:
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
