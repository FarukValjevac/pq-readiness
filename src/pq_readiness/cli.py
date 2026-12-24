"""Command line entry point: `pq-readiness domain …` and `pq-readiness repo …`.

Exit codes for `domain`: 0 all domains ready · 1 at least one partly ready or not ready · 3 at least one domain
could not be checked · 2 usage error.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from collections.abc import Sequence
from concurrent.futures import FIRST_EXCEPTION, ThreadPoolExecutor, wait
from datetime import date
from pathlib import Path
from unicodedata import category, east_asian_width

from . import __version__, agility, baseline, joint, plan, style
from .cbom import build_cbom
from .deadlines import upcoming_for_algorithm, upcoming_for_key
from .keys import LEAK_FIX, find_keys
from .libraries import find_libraries
from .output import ENV_FOLDER, target
from .progress import INTERVAL, Progress, show_progress
from .report import Assessment, Verdict, assess, failed, render_markdown, render_repo_markdown, render_terminal, worst
from .rules import load_rules
from .runtimes import find_runtimes
from .sarif import build_sarif
from .scanner import URGENCY_LABEL, Finding, rank, scan
from .tls import ProbeError, probe

EXIT_CODES = {
    Verdict.READY: 0,
    Verdict.ACTION_NEEDED: 1,
    Verdict.PARTLY_READY: 1,
    Verdict.NOT_READY: 1,
    Verdict.ERROR: 3,
}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pq-readiness",
        description="Check domains and codebases for post-quantum readiness.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    commands = parser.add_subparsers(dest="command", required=True, metavar="COMMAND")

    domain = commands.add_parser("domain", help="check the TLS key exchange and certificates of one or more domains")
    domain.add_argument("hosts", nargs="*", metavar="HOST", help="domain name, optionally with :port")
    domain.add_argument(
        "--hosts-file",
        type=Path,
        metavar="FILE",
        help="also check the domains in FILE: one per line, blank lines and # comments ignored",
    )
    _outputs(domain)
    domain.add_argument(
        "--horizon",
        type=int,
        default=365,
        metavar="DAYS",
        help="a deadline within this many days turns 'ready' into 'ready, action needed' (default: 365)",
    )

    repo = commands.add_parser("repo", help="find cryptography and crypto libraries in a codebase")
    repo.add_argument("path", nargs="?", default=".", type=Path, help="folder to scan (default: current folder)")
    repo.add_argument("--rules", type=Path, action="append", default=[], metavar="FILE", help="extra rule file")
    repo.add_argument(
        "--exclude",
        action="append",
        default=[],
        metavar="GLOB",
        help="leave out paths matching GLOB, relative to the scanned folder (repeatable), e.g. 'tests/fixtures'",
    )
    _outputs(repo)
    repo.add_argument(
        "--sarif", nargs="?", const="", metavar="FILE", help="also write SARIF 2.1.0 for GitHub code scanning"
    )
    repo.add_argument(
        "--baseline", type=Path, metavar="FILE", help="only fail on findings that are not in this baseline"
    )
    repo.add_argument("--plan", nargs="?", const="", metavar="FILE", help="also write a migration plan made by an LLM")
    repo.add_argument("--write-baseline", type=Path, metavar="FILE", help="accept all current findings into a baseline")
    return parser


def _outputs(command: argparse.ArgumentParser) -> None:
    command.add_argument(
        "--out",
        type=Path,
        metavar="DIR",
        help=f"folder for generated files (default: ${ENV_FOLDER}/YYYY-MM-DD if set, otherwise reports)",
    )
    command.add_argument("--markdown", metavar="FILE", help="where to write the Markdown report (default: in --out)")
    command.add_argument("--cbom", nargs="?", const="", metavar="FILE", help="also write a CycloneDX 1.6 CBOM")
    command.add_argument(
        "--json", nargs="?", const="", metavar="FILE", help="also write JSON for stackexpiry's joint report"
    )
    command.add_argument(
        "--no-color", action="store_true", help="no colors or symbols, also on a terminal (NO_COLOR does the same)"
    )


PARALLEL_PROBES = 8


def assess_domains(hosts: Sequence[str], horizon: int = 365, progress: Progress | None = None) -> list[Assessment]:
    """One assessment per host, in the given order; a few handshakes run at the same time.

    With several hosts, `progress` gets the number done and the total, at the start and every INTERVAL.
    """

    def one(host: str) -> Assessment:
        try:
            return assess(probe(host), horizon=horizon)
        except ProbeError as error:
            return failed(host, str(error))

    with ThreadPoolExecutor(max_workers=max(1, min(PARALLEL_PROBES, len(hosts)))) as pool:
        futures = [pool.submit(one, host) for host in hosts]
        try:
            if progress and len(hosts) > 1:
                progress(0, len(hosts))
                pending = set(futures)
                while pending:
                    done, pending = wait(pending, timeout=INTERVAL, return_when=FIRST_EXCEPTION)
                    for future in done:
                        future.result()  # an unexpected error stops the run at once
                    progress(len(hosts) - len(pending), len(hosts))
            return [future.result() for future in futures]
        finally:
            pool.shutdown(cancel_futures=True)  # after an error or Ctrl-C, start no more handshakes


def read_hosts(path: Path) -> list[str]:
    """Hosts from a file: one per line, without blank lines and `#` comments."""
    lines = (line.split("#", 1)[0].strip() for line in path.read_text().splitlines())
    return [line for line in lines if line]


def write(path: Path, text: str, label: str) -> None:
    path.write_text(text)
    print(f"{label} written to {path}")


def write_json(path: Path, data: dict[str, object], label: str) -> None:
    write(path, json.dumps(data, indent=2) + "\n", label)


def check_domains(args: argparse.Namespace) -> int:
    hosts = list(args.hosts)
    if args.hosts_file:
        try:
            hosts += read_hosts(args.hosts_file)
        except OSError as error:
            print(f"cannot read {args.hosts_file}: {error.strerror}", file=sys.stderr)
            return 2
    hosts = list(dict.fromkeys(hosts))
    if not hosts:
        print("give at least one HOST or --hosts-file FILE", file=sys.stderr)
        return 2
    with show_progress("checking {}/{} domains") as progress:
        assessments = assess_domains(hosts, args.horizon, progress)
    print(render_terminal(assessments), end="")
    write(target(args.out, args.markdown, "domains-report.md"), render_markdown(assessments), "Report")
    if args.cbom is not None:
        write_json(target(args.out, args.cbom, "domains.cbom.json"), build_cbom(assessments=assessments), "CBOM")
    if args.json is not None:
        items = joint.domain_items(assessments, date.today(), args.horizon)
        write_json(target(args.out, args.json, "domains.json"), joint.document(items), "JSON")
    return EXIT_CODES[worst(assessments)]


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    style.plain = args.no_color
    if args.command == "domain":
        return check_domains(args)
    return check_repo(args)


def print_repo_summary(findings: Sequence[Finding], action: int, upgrades: int, keys: int, leaks: int) -> None:
    """Summarize the current inventory without changing output redirected from the terminal."""
    if not sys.stdout.isatty():
        return
    counts = Counter(f.rule.severity for f in findings)
    severity = next((level for level in ("high", "medium", "low") if counts[level]), "ok")
    by_severity = ", ".join(f"{counts[level]} {level}" for level in ("high", "medium", "low"))
    rows = (
        ("Findings in code:", f"{len(findings)} ({by_severity})", severity),
        ("Libraries need action:", str(action), "medium" if action else "ok"),
        ("Runtimes to upgrade:", str(upgrades), "medium" if upgrades else "ok"),
        ("Keys and certificates:", f"{keys} ({leaks} private leaks)", "high" if leaks else "low" if keys else "ok"),
    )
    print("\n" + "─" * 40 + "\nSummary")
    for label, count, kind in rows:
        print(style.color(f"  {label:22} {count}", kind))


def _styled_item(text: str, color: str, symbol: str) -> str:
    """Decorate an item without changing its plain-text label."""
    return style.color(style.symbol(symbol) + text, color)


def _cell_width(value: str) -> int:
    """Count terminal columns for ordinary text, including wide paths and combining marks."""
    return sum(
        2 if east_asian_width(char) in ("F", "W") else 1 for char in value if category(char) not in ("Mn", "Me", "Cf")
    )


def _pad_columns(rows: Sequence[tuple[str, ...]]) -> list[tuple[str, ...]]:
    """Pad unstyled cells; ANSI codes must not count toward column widths."""
    widths = [max(map(_cell_width, column)) for column in zip(*rows, strict=True)]
    return [
        tuple(cell + " " * (width - _cell_width(cell)) for cell, width in zip(row, widths, strict=True)) for row in rows
    ]


def _print_deadline(day: str, status: str, verified: str, title: str) -> None:
    marker = style.color(style.symbol("warning"), "medium")
    day = style.color(day, "dim")
    verified = style.color(verified, "dim")
    print(f"    {marker}deadline: {day} ({status}, {verified}) {title}")


def check_repo(args: argparse.Namespace) -> int:
    """Exit code 0 when nothing needs action, 1 otherwise."""
    path, known, write_baseline = args.path, args.baseline, args.write_baseline
    if not path.is_dir():
        print(f"{path} is not a folder", file=sys.stderr)
        return 2
    try:
        accepted = baseline.read(known) if known else set()
    except (OSError, ValueError) as error:
        print(f"cannot read baseline {known}: {error}".splitlines()[0], file=sys.stderr)
        return 2
    try:
        rules = load_rules(args.rules)
    except (OSError, ValueError) as error:
        print(f"cannot load rules: {error}".splitlines()[0], file=sys.stderr)
        return 2
    with show_progress("scanning {}/{} files") as progress:
        findings = rank(scan(path, rules, args.exclude, progress))
    section = ""
    for f in findings:
        if f.rule.category != section:
            section = f.rule.category
            print(f"\n{style.color(URGENCY_LABEL[section], 'bold')}")
        location = style.color(f"{f.path}:{f.line}", "dim")
        label = f"[{f.rule.severity}] {f.rule.title} ({f.rule.algorithm}, {agility.label(f)})"
        marker = style.color(style.symbol("action"), f.rule.severity)
        print(f"  {marker}{location}  {style.color(label, f.rule.severity)}")
        print(f"    {f.snippet}")
        print(f"    fix: {f.rule.fix}")
        for d in upcoming_for_algorithm(f.rule.algorithm, date.today()):
            verified = f"verified on {d.last_verified.isoformat()}"
            _print_deadline(d.date.isoformat(), d.status, verified, d.title)
    if findings:
        print("\n" + style.color("Crypto agility:", "bold"))
        for indicator in agility.indicators(findings):
            print(f"  {indicator.name}: {indicator.value}")
            print(f"    {indicator.meaning} Next: {indicator.next_step}")
    libraries = find_libraries(path, args.exclude)
    if libraries:
        print("\n" + style.color("Crypto libraries:", "bold"))
    library_cells = _pad_columns(
        [(lib.ecosystem, lib.name, lib.version, lib.status, f"({lib.file})") for lib in libraries]
    )
    for lib, (ecosystem, package, version, status, file) in zip(libraries, library_cells, strict=True):
        color = "high" if lib.status == "classical-only" else "medium" if lib.needs_action else "ok"
        label = _styled_item(
            f"{ecosystem}  {package}  {version}  {status}", color, "action" if lib.needs_action else "ok"
        )
        location = style.color(file if lib.note else file.rstrip(), "dim")
        note = f"  {lib.note}" if lib.note else ""
        print(f"  {label}  {location}{note}")
        if lib.needs_action:
            source = style.color(f"source: {lib.source}", "dim")
            print(f"    action: {lib.action}\n    {source}")
    runtimes = find_runtimes(path, args.exclude)
    if runtimes:
        print("\n" + style.color("Runtimes:", "bold"))
    runtime_cells = _pad_columns([(r.label, r.version, r.status) for r in runtimes])
    for r, (name, version, status) in zip(runtimes, runtime_cells, strict=True):
        color, marker = ("medium", "action") if r.needs_action else ("ok", "ok")
        label = _styled_item(f"{name}  {version}  {status}", color, marker)
        location = style.color(f"({r.file})", "dim")
        print(f"  {label}  {location}")
        if r.needs_action:
            source = style.color(f"source: {r.source}", "dim")
            print(f"    action: {r.action}\n    {source}")
    old = [r for r in runtimes if r.needs_action]
    keys = find_keys(path, args.exclude)
    if keys:
        print("\n" + style.color("Keys and certificates in the repository:", "bold"))
    key_cells = _pad_columns(
        [(k.path, k.kind, k.key, k.subject, f"expires {k.expires.isoformat()}" if k.expires else "") for k in keys]
    )
    styled_keys = style.enabled()
    for k, (path_cell, *details) in zip(keys, key_cells, strict=True):
        deadlines = upcoming_for_key(k.algorithm, k.detail, date.today())
        if k.leak:
            color, marker = "high", "action"
        elif not k.readable or k.quantum_vulnerable:
            color, marker = ("medium", "warning") if deadlines and k.readable else ("low", "action")
        elif deadlines:
            color, marker = "medium", "warning"
        else:
            color, marker = "low", ""
        location = style.color(path_cell, "dim")
        prefix = style.color(style.symbol(marker), color) if marker else "  " if styled_keys else ""
        label = style.color("  ".join([*details, "LEAK" if k.leak else ""]).rstrip(), color)
        print(f"  {prefix}{location}  {label}")
        if k.leak:
            print(f"    fix: {LEAK_FIX}")
        for d in deadlines:
            verified = f"verified on {d.last_verified.isoformat()}"
            _print_deadline(d.date.isoformat(), d.status, verified, d.title)
    leaks = [k for k in keys if k.leak]
    action = [lib for lib in libraries if lib.needs_action]
    name = path.resolve().name or "repo"
    write(
        target(args.out, args.markdown, f"{name}-report.md"),
        render_repo_markdown(name, findings, libraries, keys=keys, runtimes=runtimes),
        "Report",
    )
    if args.cbom is not None:
        write_json(target(args.out, args.cbom, f"{name}.cbom.json"), build_cbom(findings, libraries, keys=keys), "CBOM")
    if args.sarif is not None:
        write_json(
            target(args.out, args.sarif, f"{name}.sarif"), build_sarif(findings, libraries, keys, runtimes), "SARIF"
        )
    if args.json is not None:
        items = joint.repo_items(
            str(path), findings, libraries, keys, runtimes, date.today(), joint.repository_name(path)
        )
        write_json(target(args.out, args.json, f"{name}.json"), joint.document(items), "JSON")
    if args.plan is not None:
        plan_file = target(args.out, args.plan, f"{name}-plan.md")
        try:
            items = plan.inventory(findings, libraries, keys, runtimes)
            text, grounded = plan.with_grounding_note(plan.generate(items, plan.openai_compatible()), items)
            plan_file.write_text(text)
            note = "" if grounded else " (with a coverage note: the model missed or invented items)"
            print(f"Migration plan written to {plan_file}{note}")
        except OSError as error:
            print(
                f"Migration plan failed: {error}. Is the model endpoint running? See PQ_LLM_BASE_URL.", file=sys.stderr
            )
        except plan.AnswerError as error:
            print(f"Migration plan failed: {error}. Check PQ_LLM_BASE_URL and PQ_LLM_MODEL.", file=sys.stderr)
    if write_baseline:
        baseline.write(write_baseline, findings, libraries, keys, runtimes)
        count = len(findings) + len(action) + len(leaks) + len(old)
        print_repo_summary(findings, len(action), len(old), len(keys), len(leaks))
        print(f"Baseline with {count} item(s) written to {write_baseline}")
        return 0
    if known:
        new = [f for f in findings if baseline.fingerprint(f) not in accepted]
        new_libs = [lib for lib in action if baseline.fingerprint(lib) not in accepted]
        new_keys = [k for k in leaks if baseline.fingerprint(k) not in accepted]
        new_runtimes = [r for r in old if baseline.fingerprint(r) not in accepted]
        for f in new:
            print(f"NEW  {f.path}:{f.line}  {f.rule.title}")
        for lib in new_libs:
            print(f"NEW  {lib.file}  {lib.name} {lib.version} ({lib.status})")
        for k in new_keys:
            print(f"NEW  {k.path}  {k.label}")
        for r in new_runtimes:
            print(f"NEW  {r.file}  {r.label} {r.version} (upgrade to {r.target})")
        total = len(new) + len(new_libs) + len(new_keys) + len(new_runtimes)
        print_repo_summary(findings, len(action), len(old), len(keys), len(leaks))
        print(f"{total} new item(s) compared with the baseline")
        return 1 if total else 0
    print_repo_summary(findings, len(action), len(old), len(keys), len(leaks))
    keys_note = f", {len(keys)} key(s) and certificate(s) stored ({len(leaks)} private)" if keys else ""
    runtimes_note = f", {len(old)} of {len(runtimes)} runtime(s) need an upgrade" if runtimes else ""
    print(
        f"{len(findings)} finding(s) in code{keys_note}, "
        f"{len(action)} of {len(libraries)} crypto librar(ies) need action{runtimes_note}"
    )
    return 1 if findings or action or leaks or old else 0


if __name__ == "__main__":
    raise SystemExit(main())
