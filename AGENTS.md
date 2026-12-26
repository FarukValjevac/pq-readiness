# AGENTS.md

pq-readiness is a Python command-line tool and GitHub Action that checks domains (TLS key exchange, certificate
chains) and codebases (cryptography in code, keys, libraries, runtimes) for post-quantum readiness, and writes
reports, a CycloneDX CBOM and SARIF. Its sibling [stackexpiry](https://github.com/FarukValjevac/stackexpiry) (Go)
shows by when things must change and imports this repository's deadlines.

## Commands

| Task | Command |
|---|---|
| Install (Python 3.15 and all dependencies, from `uv.lock`) | `uv sync` |
| Lint | `uv run ruff check` |
| Format check (fix with `uv run ruff format`) | `uv run ruff format --check` |
| Type check (strict, `src/` and `tests/`) | `uv run mypy` |
| All tests (offline, a few seconds) | `uv run pytest` |
| One test file / one test | `uv run pytest tests/test_rules.py` / `uv run pytest tests/test_rules.py::test_name` |
| Live TLS tests (need internet) | `PQ_NETWORK_TESTS=1 uv run pytest` |
| Run the tool | `uv run pq-readiness domain example.com` / `uv run pq-readiness repo tests/fixtures/sample-app` |
| Self-scan, as CI's `scan` job | `uv run pq-readiness repo . --baseline .pq-readiness-baseline.json` |

`pq-readiness repo` exits 1 when something needs action; on `tests/fixtures/sample-app` that is expected.

## Layout

- `src/pq_readiness/cli.py`: the `domain` and `repo` commands; output file names and exit codes.
- `src/pq_readiness/tls.py`, `certs.py`, `report.py`: TLS probe, certificate chain analysis, verdicts and reports.
- `src/pq_readiness/scanner.py`, `rules.py`, `rules/*.yaml`: line-by-line code scan with YAML rules. The rule format
  is documented at the top of `rules.py`.
- `src/pq_readiness/keys.py`: key and certificate files in a codebase; metadata only, never key material.
- `src/pq_readiness/libraries.py` + `libraries.yaml`, `runtimes.py` + `runtimes.yaml`: lockfiles and runtime
  versions against a hand-curated catalogue with sources.
- `src/pq_readiness/deadlines.py` + `deadlines.yaml`: published deadlines. Shared with stackexpiry (see Traps).
- `scripts/check_deadlines.py`: run monthly by `.github/workflows/deadlines-check.yml`; opens a `data` issue for
  each deadline not verified for 90 days or whose source fails or redirects. Not part of the package.
- `src/pq_readiness/agility.py`, `baseline.py`, `plan.py`: hard-coded vs configurable, accepted findings, the
  optional LLM migration plan.
- `src/pq_readiness/cbom.py`, `sarif.py`, `output.py`: CycloneDX 1.6 CBOM, SARIF 2.1.0, where files are written.
- `tests/`: one `test_<module>.py` per module. `tests/fixtures/sample-app/` is a small project with known findings,
  `tests/fixtures/lockfiles/` one lockfile per ecosystem, `tests/schemas/` the SARIF schema.
- `action.yml`: the composite GitHub Action (runs `repo` with `--sarif`, optional baseline and upload).
- `docs/approach.md`: method, classification and limits. `CHANGELOG.md`: one section per release.

## Conventions

- Python 3.15 only (`requires-python = ">=3.15"`): its `ssl` module is the first that sets and reports TLS
  key-exchange groups. Do not lower it.
- Ruff (line length 120, rules E, F, I, B, UP, SIM) and mypy strict; every function typed.
- Rules, libraries, runtimes and deadlines are data. Add YAML, not code. Library, runtime and deadline entries need
  a primary source (release notes, changelog, standards body); the library loader rejects entries without an https
  source.
- A new rule needs a positive and a negative case in `tests/test_rules_builtin.py`.
- Tests are offline. Anything that needs the network is marked `@network` (see `tests/test_tls.py`) and skipped by
  default.
- Commits and pull request titles: `feat:`, `fix:`, `test:`, `docs:`, `refactor:`, `ci:`, `chore:`, imperative,
  under 72 characters. One issue, one branch (`<issue>-<slug>`), one pull request with `Closes #<issue>`.
- Before you merge a pull request or turn on its auto-merge, post the review that was done on it as a "comment" review
  that starts with "Automated review": the findings and what was fixed, or that nothing was found. Never word it as the
  maintainer's own review, and never post a review that did not happen (D43).
- The README describes only what works today. Update it in the same pull request when behaviour, flags or
  environment variables change. Details: `CONTRIBUTING.md`.
- Never expose a secret: no tokens, keys, passwords, `.env` contents, private repository names, local paths or
  private contact data in code, tests, docs, commits, issues, pull requests or pasted logs. Test data uses made-up
  values. If you find a secret, do not repeat it anywhere; report it privately as [SECURITY.md](SECURITY.md)
  describes.

## Traps

- **The self-scan scans this repository, tests and fixtures included.** New lines that mention RSA, ECDSA, JWT
  algorithms, keys and so on (in tests, rules or docs) make CI's `scan` job fail. If the new findings are intended,
  run `uv run pq-readiness repo . --write-baseline .pq-readiness-baseline.json` and commit the baseline with
  the change.
- **Tests run in a temporary working directory** (`tests/conftest.py`), and `PQ_READINESS_OUT` is unset there. Build
  paths to fixtures from `Path(__file__)`, never relative to the current directory.
- **`deadlines.yaml` is read by stackexpiry** from release tags. Keep its path, field names and meaning, and never
  rename or reuse an `id`. New entries with the existing fields are fine; anything else is a breaking change for
  stackexpiry and needs the maintainer's decision first
  (`docs/INTERFACES.md`, C1).
- **Reports go to `reports/`**, or to `--out`, or to `$PQ_READINESS_OUT/<date>/` if that variable is set in your
  shell (check before looking for a report). The folder ignores itself; never commit generated reports.
- **Never put key material, secrets or source code into outputs** or into the `--plan` request. Only metadata
  (algorithm, size, file, line) leaves the scan.
- **No network except the checked domains** and, with `--plan`, the configured model endpoint. No telemetry.
- `docs/material/` is ignored by Git on purpose; do not add it.
- **Releases run from the release pull request** that release-please keeps up to date (D27, CONTRIBUTING,
  Releases). Never edit `version` in `pyproject.toml` or `uv.lock`, the README's Action version or a released
  `CHANGELOG.md` section by hand: release-please writes them. Merging that pull request publishes the release:
  it creates the `v*` tag and starts `release.yml`, which uploads to PyPI (D38). An agent
  squash-merges it once it has been reviewed and every check on its newest commit is green; the maintainer's approving
  review merges it too (D40, D41). Never merge it on a red or running check, and never push a tag or publish a release
  by hand.

## Definition of done

Before saying a task is finished, run and pass:

1. `uv run ruff check`
2. `uv run ruff format --check`
3. `uv run mypy`
4. `uv run pytest`
5. `uv run pq-readiness repo . --baseline .pq-readiness-baseline.json` (exit 0)

If one fails and you cannot fix it, say which and paste the error. Do not report the task as done.

## More

- How to contribute, add rules or catalogue entries, and how releases work: `CONTRIBUTING.md`
- What comes next: `docs/implementation-plan.md`. Decisions made so far, with who and why: `docs/DECISIONS.md`. Add a new decision there in the same pull request.
- What stackexpiry reads from this repository, and how to change it: `docs/INTERFACES.md`
- Method and limits: `docs/approach.md`
- Security reports: `SECURITY.md`
