# Contributing

Contributions are welcome. pq-readiness answers one question: where does a domain or a codebase depend on
cryptography that has to change for post-quantum, and what do you fix first? Most contributions fall into a few
groups: adding a code rule, adding a library or runtime to the catalogue, adding a deadline, improving an output
format, or fixing a bug.

Setup should never be the hard part. There is no database, no server, no API key and no `.env` file.

## Development loop

You need one thing: [uv](https://docs.astral.sh/uv/). It installs Python 3.15 and every dependency, pinned in
`uv.lock`, on first use.

```sh
git clone https://github.com/FarukValjevac/pq-readiness
cd pq-readiness
uv sync
uv run ruff check                                   # lint, same as CI
uv run ruff format --check                          # formatting; `uv run ruff format` fixes it
uv run mypy                                         # strict type check of src/ and tests/
uv run pytest                                       # all tests, offline, a few seconds
uv run pq-readiness repo tests/fixtures/sample-app  # try the command
```

CI checks every pull request with the same four commands (`check`), and pq-readiness scans its own repository
against `.pq-readiness-baseline.json` (`scan`). GitHub's CodeQL scans the code, and dependency review blocks new
dependencies with known vulnerabilities. You do not have to run these yourself before pushing; if a check fails, its
log says what to fix.

Dependabot opens one grouped pull request a month for Python packages (`uv.lock`) and one for GitHub Actions; CI
checks them like any other pull request.

### What you do not need

- **No database.** Rules, the library and runtime catalogues and the deadlines are YAML files in
  `src/pq_readiness/`.
- **No network for tests.** Tests run offline. The few live TLS tests are skipped unless you set
  `PQ_NETWORK_TESTS=1`.
- **No accounts or tokens.** Nothing in development needs a secret. `--plan` talks to a local model by default.

## Tests

Every pull request should include a test and keep `uv run pytest` green.

- Every test runs in its own temporary folder (`tests/conftest.py`), so reports never land in the repository.
- **Sample data** lives in `tests/fixtures/`: `sample-app/` is a small project with known findings, `lockfiles/` holds
  one lockfile per ecosystem. Change a fixture only together with the tests that depend on it.
- **Output formats** are validated against their official schemas: SARIF against `tests/schemas/`, the CBOM with
  the CycloneDX library's validator.

## Rules, libraries and runtimes

All three are data, so adding one needs no code change.

- **Code rule:** one entry in a file in `src/pq_readiness/rules/`. The format is documented at the top of
  `src/pq_readiness/rules.py`. Keep patterns specific enough to avoid noise, and add a positive and a negative test
  case to `tests/test_rules_builtin.py`.
- **Library:** an entry in `src/pq_readiness/libraries.yaml` under its ecosystem, with `status`, a `note`, a `source`
  and, for classical-only libraries, `advice`.
- **Runtime:** the first version with ML-KEM / ML-DSA in `src/pq_readiness/runtimes.yaml`, with a note and a source.

Rules for every entry:

- **The source is a primary source**: the project's own release notes or changelog, or a standards body. Not a blog
  post, not a forum answer, not a model's memory.
- **A status or version is the one the source states.** The loader rejects entries without a source.

## Deadlines

Deadlines (`src/pq_readiness/deadlines.yaml`) are shared with
[stackexpiry](https://github.com/FarukValjevac/stackexpiry), which imports them. How to add one will be described
here once their shared format is settled. Until then, propose a deadline with the
[new deadline form](https://github.com/FarukValjevac/pq-readiness/issues/new?template=new-deadline.yml).

## Pull requests

- Keep each pull request to one change. Small pull requests get reviewed and merged faster.
- Use prefixed commit messages: `feat:`, `fix:`, `test:`, `docs:`, `refactor:`, `ci:`, `chore:`.
- Keep the code minimal. If the same result works with less code, prefer less code.
- Update the README when the change is visible to users; it describes only what works today.
- Every pull request needs green CI and the maintainer's approval before it can be merged. A push after the
  approval needs a new approval.

## Releases

The maintainer bumps `version` in `pyproject.toml`, adds the release to `CHANGELOG.md`, merges, then tags and
publishes it: `git tag -a v1.2.0 -m v1.2.0 && git push origin v1.2.0`, then
`gh release create v1.2.0 --generate-notes`. The README's install and Action examples point to the latest tag.

## AI-assisted contributions

AI-assisted pull requests are welcome. The bar is the same as for any other pull request: you are responsible for
what you submit.

If you work with a coding agent, give it the [agent skills](https://github.com/FarukValjevac/agent-skills) this
project is built with:

- [github-story-to-merge](https://github.com/FarukValjevac/agent-skills/tree/main/skills/github-story-to-merge):
  one issue, one branch, prefixed commits, a pull request that closes the issue, green CI. This is how changes to
  pq-readiness are made.
- [agents-md-from-codebase](https://github.com/FarukValjevac/agent-skills/tree/main/skills/agents-md-from-codebase):
  gives your agent the project's real commands and conventions before it starts.

Installation for each agent is in the [skills README](https://github.com/FarukValjevac/agent-skills#installation).

- **Understand your diff.** If a reviewer asks why a line is there, you should be able to answer.
- **Test it for real.** Run the scan on a real project or domain, not only the generated tests.
- **Keep it scoped.** Remove unrelated reformatting and renames before you open the pull request.
- **No invented facts.** Every date, version and algorithm claim must be checked against its primary source. A wrong
  "post-quantum ready" is a bug that ships to every user.

You do not need to label a pull request as AI-assisted. Pull requests that are clearly unreviewed output (large
unexplained diffs, claims without sources, tests that do not run) will get change requests or be closed.

## Reporting issues

[Open an issue](https://github.com/FarukValjevac/pq-readiness/issues/new/choose) and pick a form:

- **Bug report**: the version (`pq-readiness --version`), the command, the domain or a minimal copy of the scanned
  file, what happened and what you expected.
- **Wrong deadline**: the deadline shown, what is wrong, and its primary source.
- **New deadline**: what changes, the date, the primary source and the fix.

Security problems go through private reporting, not a public issue: see [SECURITY.md](SECURITY.md).
