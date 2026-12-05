"""Command line entry point: `pq-readiness domain …` and `pq-readiness repo …`.

Exit codes for `domain`: 0 all domains ready · 1 at least one partly ready or not ready · 3 at least one domain
could not be checked · 2 usage error.
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from . import __version__
from .report import Assessment, Verdict, assess, failed, render_markdown, render_terminal, worst
from .rules import load_rules
from .scanner import scan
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

    repo = commands.add_parser("repo", help="find cryptography and crypto libraries in a codebase")
    repo.add_argument("path", nargs="?", default=".", type=Path, help="folder to scan (default: current folder)")
    repo.add_argument("--rules", type=Path, action="append", default=[], metavar="FILE", help="extra rule file")
    return parser


def assess_domains(hosts: Sequence[str]) -> list[Assessment]:
    assessments: list[Assessment] = []
    for host in hosts:
        try:
            assessments.append(assess(probe(host)))
        except ProbeError as error:
            assessments.append(failed(host, str(error)))
    return assessments


def check_domains(hosts: Sequence[str], markdown: Path | None = None) -> int:
    assessments = assess_domains(hosts)
    print(render_terminal(assessments), end="")
    if markdown:
        markdown.write_text(render_markdown(assessments))
        print(f"Markdown report written to {markdown}")
    return EXIT_CODES[worst(assessments)]


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "domain":
        return check_domains(args.hosts, args.markdown)
    return check_repo(args.path, args.rules)


def check_repo(path: Path, extra_rules: list[Path]) -> int:
    """Exit code 0 without findings, 1 with findings."""
    if not path.is_dir():
        print(f"{path} is not a folder", file=sys.stderr)
        return 2
    findings = scan(path, load_rules(extra_rules))
    for f in findings:
        print(f"{f.path}:{f.line}  [{f.rule.severity}] {f.rule.title} ({f.rule.algorithm})\n    {f.snippet}")
    print(f"{len(findings)} finding(s)")
    return 1 if findings else 0


if __name__ == "__main__":
    raise SystemExit(main())
