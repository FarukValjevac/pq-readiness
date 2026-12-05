"""Command line entry point: `pq-readiness domain …` and `pq-readiness repo …`."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence

from . import __version__
from .tls import ProbeError, probe


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pq-readiness",
        description="Check domains and codebases for post-quantum readiness.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    commands = parser.add_subparsers(dest="command", required=True, metavar="COMMAND")

    domain = commands.add_parser("domain", help="check the TLS key exchange and certificates of one or more domains")
    domain.add_argument("hosts", nargs="+", metavar="HOST", help="domain name, optionally with :port")

    repo = commands.add_parser("repo", help="find cryptography and crypto libraries in a codebase")
    repo.add_argument("path", nargs="?", default=".", help="folder to scan (default: current folder)")
    return parser


def check_domains(hosts: Sequence[str]) -> int:
    """Probe each host and print one line per host. Exit code 1 if any host failed or isn't post-quantum."""
    worst = 0
    for host in hosts:
        try:
            result = probe(host)
        except ProbeError as error:
            print(f"{host}: error: {error}")
            worst = max(worst, 1)
            continue
        print(f"{result.host}:{result.port}  {result.tls_version}  {result.group or '?'}  ({result.group_kind})")
        if not result.post_quantum:
            worst = max(worst, 1)
    return worst


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "domain":
        return check_domains(args.hosts)
    print(f"`{args.command}` is not implemented yet.", file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
