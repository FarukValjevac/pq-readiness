"""Find known crypto libraries in lockfiles and report their post-quantum status."""

from __future__ import annotations

import json
import re
import tomllib
from collections.abc import Iterator, Sequence
from dataclasses import dataclass
from datetime import date
from importlib import resources
from pathlib import Path
from typing import Any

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
    source: str = ""
    advice: str = ""

    @property
    def action(self) -> str:
        """What to do about it: the upgrade target or the replacement, empty when nothing needs to change."""
        return self.advice if self.needs_action else ""

    @property
    def needs_action(self) -> bool:
        return self.status in ("classical-only", "upgrade")

    @property
    def purl(self) -> str:
        """The package URL (`pkg:npm/jose@6.1.0`); without `@version` when the lockfile names no version."""
        name = self.name.replace(":", "/") if self.ecosystem == "maven" else self.name
        if self.ecosystem == "npm" and name.startswith("@"):
            name = "%40" + name[1:]  # purl encodes the scope's @
        version = "" if self.version in ("", "?") else f"@{self.version}"
        return f"pkg:{PURL_TYPES[self.ecosystem]}/{name}{version}"


PURL_TYPES = {
    "pypi": "pypi",
    "npm": "npm",
    "maven": "maven",
    "nuget": "nuget",
    "golang": "golang",
    "cargo": "cargo",
    "packagist": "composer",
    "rubygems": "gem",
}
STATUSES = ("classical-only", "pq-since", "pq-library")
GENERIC = "Check the library's post-quantum roadmap or move to a library with ML-KEM / ML-DSA."


class CatalogueError(ValueError):
    """The library catalogue is invalid; the message names the entry."""


def _catalogue() -> dict[str, Any]:
    return dict(yaml.safe_load(resources.files("pq_readiness").joinpath("libraries.yaml").read_text()))


def validate(data: dict[str, Any]) -> dict[str, dict[str, dict[str, str]]]:
    """Every entry needs a known status, a note and a source; pq-since entries need a version."""
    if not isinstance(data.get("reviewed"), date):
        raise CatalogueError("libraries.yaml needs a 'reviewed' date")
    catalogue: dict[str, dict[str, dict[str, str]]] = {}
    for ecosystem, libs in (data.get("libraries") or {}).items():
        for name, info in libs.items():
            where = f"libraries.yaml: {ecosystem} {name}"
            if info.get("status") not in STATUSES:
                raise CatalogueError(f"{where}: status must be one of {', '.join(STATUSES)}")
            if not info.get("note") or not str(info.get("source", "")).startswith("https://"):
                raise CatalogueError(f"{where}: needs a note and an https source")
            if info["status"] == "pq-since" and not info.get("version"):
                raise CatalogueError(f"{where}: pq-since needs a version")
            catalogue.setdefault(ecosystem, {})[name.lower()] = {k: str(v) for k, v in info.items()}
    return catalogue


def known() -> dict[str, dict[str, dict[str, str]]]:
    return validate(_catalogue())


def reviewed() -> date:
    """When the catalogue was last checked against the libraries' release notes."""
    value = _catalogue()["reviewed"]
    assert isinstance(value, date)
    return value


def _version_tuple(version: str) -> tuple[int, ...]:
    return tuple(int(n) for n in re.findall(r"\d+", version)[:4])


def _packages(path: Path) -> Iterator[tuple[str, str, str]]:
    """(ecosystem, name, version) from one lockfile."""
    name, text = path.name, path.read_text(errors="replace")
    if name == "package-lock.json":
        data = json.loads(text)
        if "packages" in data:
            for key, info in data["packages"].items():
                _, separator, package = ("/" + key).rpartition("/node_modules/")
                if separator and package and isinstance(info, dict) and "version" in info:
                    yield "npm", str(info.get("name") or package), str(info["version"])  # `name`: an alias's package
        else:
            yield from _npm_dependencies(data.get("dependencies", {}))
    elif name in ("uv.lock", "poetry.lock"):
        for package in tomllib.loads(text).get("package", []):
            yield "pypi", str(package.get("name", "")), str(package.get("version", ""))
    elif name == "Pipfile.lock":
        data = json.loads(text)
        for category in ("default", "develop"):
            for package, info in data.get(category, {}).items():
                version = info.get("version")
                yield "pypi", package, version.removeprefix("==") if isinstance(version, str) else "?"
    elif re.fullmatch(r"requirements.*\.txt", name):
        extras = r"(?:\[[ \t]*[A-Za-z0-9_.\-]+(?:[ \t]*,[ \t]*[A-Za-z0-9_.\-]+)*[ \t]*\][ \t]*)?"
        for match in re.finditer(r"^[ \t]*([A-Za-z0-9_.\-]+)[ \t]*" + extras + r"==[ \t]*([^\s;#]+)", text, re.M):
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
    elif name == "bun.lock":
        yield from _bun(text)
    elif name == "composer.lock":
        data = json.loads(text)
        for package in (data.get("packages") or []) + (data.get("packages-dev") or []):
            if isinstance(package, dict) and package.get("name"):
                yield "packagist", str(package["name"]), str(package.get("version", "?")).removeprefix("v")
    elif name == "Gemfile.lock":
        in_specs = False
        for line in text.splitlines():
            if not line.startswith(" "):
                in_specs = False
            elif line.strip() == "specs:":
                in_specs = True
            elif in_specs and (gem := re.fullmatch(r"    ([\w.\-]+) \(([^)\s]+)\)", line)):
                yield "rubygems", gem[1], gem[2]
    elif name == "gradle.lockfile":
        for match in re.finditer(r"^([\w.\-]+):([\w.\-]+):([^=\s]+)=", text, re.M):
            yield "maven", f"{match[1]}:{match[2]}", match[3]


def _npm_dependencies(dependencies: dict[str, Any]) -> Iterator[tuple[str, str, str]]:
    """npm v1 lockfiles store resolved packages in a nested dependency tree."""
    for name, info in dependencies.items():
        if isinstance(info, dict):
            if "version" in info:
                version = str(info["version"])
                yield "npm", *(_alias(version) or (name, version))
            yield from _npm_dependencies(info.get("dependencies", {}))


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


def _alias(spec: str) -> tuple[str, str] | None:
    """The package an npm alias points to: `npm:name@1.2.3` → (name, 1.2.3); None without `npm:` or a version."""
    name, version = _split_spec(spec.removeprefix("npm:"))
    return (name, version) if spec.startswith("npm:") and version else None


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
        version = re.search(r'^\s+version(:?)\s+"?([^"\s]+)"?', body, re.M)
        name, wanted = _split_spec(first)
        if alias := _alias(wanted):
            name = alias[0]
        elif version and not version[1] and wanted.startswith("npm:"):
            name = wanted.removeprefix("npm:")  # v1 alias without a range; in Berry `npm:latest` is a tag
        if version and name and not name.startswith("__"):
            yield "npm", name, version[2]


def _bun(text: str) -> Iterator[tuple[str, str, str]]:
    """Bun's text lockfile stores resolved package names and versions in arrays."""
    # Strip trailing commas outside JSON strings, preserving escaped quotes and punctuation in URLs.
    clean = re.sub(r'("(?:[^"\\]|\\.)*")|,(?=\s*[}\]])', lambda match: match[1] or "", text)
    data = json.loads(clean)
    if not isinstance(data, dict) or not isinstance(packages := data.get("packages"), dict):
        return
    for entry in packages.values():
        if isinstance(entry, list) and entry and isinstance(spec := entry[0], str):
            name, _, version = spec.rpartition("@")
            if name and version:
                yield "npm", name, version


def find_libraries(root: Path, exclude: Sequence[str] = ()) -> list[Library]:
    catalogue = known()
    found: dict[tuple[str, str, str], Library] = {}
    for path in files(root, exclude=exclude):
        try:
            packages = list(_packages(path))
        except ValueError, tomllib.TOMLDecodeError, yaml.YAMLError, AttributeError, TypeError, RecursionError:
            continue  # not a lockfile we can read, or nested too deeply; the rest of the scan continues
        for ecosystem, name, version in packages:
            info = catalogue.get(ecosystem, {}).get(name.lower())
            if not info:
                continue
            status = info["status"]
            if status == "pq-since":
                status = "pq-capable" if _version_tuple(version) >= _version_tuple(info["version"]) else "upgrade"
            note = info["note"] + (f" (upgrade to {info['version']}+)" if status == "upgrade" else "")
            rel = path.relative_to(root).as_posix()
            if status == "upgrade":
                advice = f"Upgrade to {info['version']} or newer."
            else:
                text = info.get("advice", "").rstrip(".")
                advice = f"{text[:1].upper()}{text[1:]}." if text else GENERIC
            library = Library(ecosystem, name, version, rel, status, note, info["source"], advice)
            found.setdefault((ecosystem, name, version), library)
    return sorted(found.values(), key=lambda lib: (lib.ecosystem, lib.name))
