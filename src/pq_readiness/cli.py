"""Command line entry point: `pq-readiness domain …` and `pq-readiness repo …`.

Exit codes for `domain`: 0 all domains ready · 1 at least one partly ready or not ready · 3 at least one domain
could not be checked · 2 usage error.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence
from pathlib import Path

from . import __version__, baseline, plan
from .cbom import build_cbom
from .libraries import find_libraries
from .report import Assessment, Verdict, assess, failed, render_markdown, render_terminal, worst
from .rules import load_rules
from .sarif import build_sarif
from .scanner import URGENCY_LABEL, rank, scan
from .tls import ProbeError, probe

EXIT_CODES = {Verdict.READY: 0, Verdict.PARTLY_READY: 1, Verdict.NOT_READY: 1, Verdict.ERROR: 3}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pq-readiness",
        description="Check domains and codebases for post-quantum readiness.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    commands = parser.add_subparsers(dest="command", required=True, metavar="COMMAND")

    domain = commands.add_parser("domain", help="check the TLS key exchange and certificates of one or more domains")
    domain.add_argument("hosts", nargs="+", metavar="HOST", help="domain name, optionally with :port")
    domain.add_argument("--markdown", type=Path, metavar="FILE", help="also write the report as Markdown")
    domain.add_argument("--cbom", type=Path, metavar="FILE", help="also write a CycloneDX 1.6 CBOM")

    repo = commands.add_parser("repo", help="find cryptography and crypto libraries in a codebase")
    repo.add_argument("path", nargs="?", default=".", type=Path, help="folder to scan (default: current folder)")
    repo.add_argument("--rules", type=Path, action="append", default=[], metavar="FILE", help="extra rule file")
    repo.add_argument("--cbom", type=Path, metavar="FILE", help="also write a CycloneDX 1.6 CBOM")
    repo.add_argument("--sarif", type=Path, metavar="FILE", help="also write SARIF 2.1.0 for GitHub code scanning")
    repo.add_argument(
        "--baseline", type=Path, metavar="FILE", help="only fail on findings that are not in this baseline"
    )
    repo.add_argument("--plan", type=Path, metavar="FILE", help="write a migration plan made by an LLM (see README)")
    repo.add_argument("--write-baseline", type=Path, metavar="FILE", help="accept all current findings into a baseline")
    return parser


def assess_domains(hosts: Sequence[str]) -> list[Assessment]:
    assessments: list[Assessment] = []
    for host in hosts:
        try:
            assessments.append(assess(probe(host)))
        except ProbeError as error:
            assessments.append(failed(host, str(error)))
    return assessments


def write_json(path: Path | None, data: dict[str, object], label: str) -> None:
    if path:
        path.write_text(json.dumps(data, indent=2) + "\n")
        print(f"{label} written to {path}")


def check_domains(hosts: Sequence[str], markdown: Path | None = None, cbom: Path | None = None) -> int:
    assessments = assess_domains(hosts)
    print(render_terminal(assessments), end="")
    if markdown:
        markdown.write_text(render_markdown(assessments))
        print(f"Markdown report written to {markdown}")
    write_json(cbom, build_cbom(assessments=assessments), "CBOM")
    return EXIT_CODES[worst(assessments)]


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "domain":
        return check_domains(args.hosts, args.markdown, args.cbom)
    return check_repo(args.path, args.rules, args.cbom, args.sarif, args.baseline, args.write_baseline, args.plan)


def check_repo(
    path: Path,
    extra_rules: list[Path],
    cbom: Path | None = None,
    sarif: Path | None = None,
    known: Path | None = None,
    write_baseline: Path | None = None,
    plan_file: Path | None = None,
) -> int:
    """Exit code 0 when nothing needs action, 1 otherwise."""
    if not path.is_dir():
        print(f"{path} is not a folder", file=sys.stderr)
        return 2
    findings = rank(scan(path, load_rules(extra_rules)))
    section = ""
    for f in findings:
        if f.rule.category != section:
            section = f.rule.category
            print(f"\n{URGENCY_LABEL[section]}")
        print(f"  {f.path}:{f.line}  [{f.rule.severity}] {f.rule.title} ({f.rule.algorithm})\n    {f.snippet}")
        print(f"    fix: {f.rule.fix}")
    libraries = find_libraries(path)
    if libraries:
        print("\nCrypto libraries:")
    for lib in libraries:
        print(f"  {lib.ecosystem:6} {lib.name} {lib.version}  {lib.status}  ({lib.file}) {lib.note}")
    action = [lib for lib in libraries if lib.needs_action]
    write_json(cbom, build_cbom(findings, libraries), "CBOM")
    write_json(sarif, build_sarif(findings, libraries), "SARIF")
    if plan_file:
        try:
            items = plan.inventory(findings, libraries)
            text, grounded = plan.with_grounding_note(plan.generate(items, plan.openai_compatible()), items)
            plan_file.write_text(text)
            note = "" if grounded else " (with a coverage note: the model missed or invented items)"
            print(f"Migration plan written to {plan_file}{note}")
        except OSError as error:
            print(
                f"Migration plan failed: {error}. Is the model endpoint running? See PQ_LLM_BASE_URL.", file=sys.stderr
            )
    if write_baseline:
        baseline.write(write_baseline, findings, libraries)
        print(f"Baseline with {len(findings) + len(action)} item(s) written to {write_baseline}")
        return 0
    if known:
        accepted = baseline.read(known)
        new = [f for f in findings if baseline.fingerprint(f) not in accepted]
        new_libs = [lib for lib in action if baseline.fingerprint(lib) not in accepted]
        for f in new:
            print(f"NEW  {f.path}:{f.line}  {f.rule.title}")
        for lib in new_libs:
            print(f"NEW  {lib.file}  {lib.name} {lib.version} ({lib.status})")
        print(f"{len(new) + len(new_libs)} new item(s) compared with the baseline")
        return 1 if new or new_libs else 0
    print(f"{len(findings)} finding(s) in code, {len(action)} of {len(libraries)} crypto librar(ies) need action")
    return 1 if findings or action else 0


if __name__ == "__main__":
    raise SystemExit(main())
