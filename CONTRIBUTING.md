# Contributing

Contributions are welcome. pq-readiness answers one question: where does a domain or a codebase depend on
cryptography that has to change for post-quantum, and what do you fix first? Most contributions fall into a few
groups: adding a code rule, adding a library or runtime to the catalogue, adding a deadline, improving an output
format, or fixing a bug.

Setup should never be the hard part. There is no database, no server, no API key and no `.env` file.

## Picking an issue

Issues labelled
[`contributions welcome`](https://github.com/FarukValjevac/pq-readiness/labels/contributions%20welcome) are open to
everyone, whether this is your first contribution or your tenth. The small, easy ones also carry
[`good first issue`](https://github.com/FarukValjevac/pq-readiness/labels/good%20first%20issue). To take an issue,
comment that you take it and start working; you do not need to wait for permission. An issue someone has taken in a
comment is theirs, so pick one nobody has claimed. If you stop working on an issue, say so in a comment and it becomes
free again. Take an issue only when you can finish it soon: open a pull request within 12 hours of your comment.
Without one, the issue is unassigned and becomes free again.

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

A deadline is a published date after which cryptography that is acceptable today stops being acceptable: a browser
distrusts a key type, a standards body deprecates or disallows an algorithm. Every deadline is one entry in
`src/pq_readiness/deadlines.yaml`, with no code change needed to add one. You can add or fix one in the GitHub web
editor; CI checks it against `src/pq_readiness/deadlines.schema.json` and tells you which field is wrong.

[stackexpiry](https://github.com/FarukValjevac/stackexpiry) imports this file from the latest pq-readiness release
once a month and shows the same deadlines on its timeline, so an entry added here reaches both tools.

The shape of an entry:

```yaml
schema_version: 1
deadlines:
  - id: example-rsa-2048-ca             # kebab-case, unique, never renamed or reused
    title: Example browser stops trusting RSA-2048 CA keys
    date: 2028-01-01                    # the day the change takes effect
    status: announced                   # how certain the date is: final | announced | draft
    kind: distrust                      # what happens on the date: distrust | deprecation | disallowed
    applies_to:                         # at least one of the two
      certificates: {role: ca, key_types: [RSA], key_details: [2048 bits]}  # role: ca | any
      algorithms: [RSA]                 # algorithms found in code
    fix: Get a certificate chain without RSA-2048 CA keys before the date.
    source: https://example.com/announcement
    last_verified: 2026-12-07           # the day you checked the source
```

Every field is required except `key_details` and one of the two `applies_to` keys. Dates are `YYYY-MM-DD`.

Rules for every entry:

- **The source is a primary source**: the browser's, vendor's or standards body's own announcement. Not a blog post
  about it, not a forum answer, not a model's memory.
- **The date is the one the source states.** "After 2030" means 2031-01-01. If the source only gives a month or a
  quarter, use its first day and say so in `fix`.
- **`status` follows the source**: `draft` for a draft or a proposal, `announced` for a stated plan, `final` for a
  published standard or a shipped change.
- **`fix` says what to do**, in one or two short sentences.
- **`last_verified` is the day you read the source.** When you check an entry and nothing changed, update only this
  date. When a draft is published as final, update `status`, `source` and anything that changed.

What counts as a breaking change: renaming or removing a field, changing what a field or a value means, renaming or
reusing an `id`. It needs an issue first, because stackexpiry reads the file, and it raises `schema_version`. Removing a
withdrawn entry needs an issue too, but no version bump. Adding an entry, fixing a date or a source, extending
`applies_to` and adding a new optional field are not breaking changes.

## Pull requests

- The pull request form asks what you change and why, and how you tested it; the same form is used in
  [stackexpiry](https://github.com/FarukValjevac/stackexpiry).
- Keep each pull request to one change. Small pull requests get reviewed and merged faster.
- Use prefixed commit messages: `feat:`, `fix:`, `test:`, `docs:`, `refactor:`, `ci:`, `chore:`.
- Keep the code minimal. If the same result works with less code, prefer less code.
- Update the README when the change is visible to users; it describes only what works today.
- Every pull request needs green CI before it can be merged; no approving review is required (D33). The
  maintainer approves pull requests from external contributors before they merge (see
  [Maintainers](#maintainers)).
- Pull requests are merged only with "Squash and merge": one commit on `main` per pull request, titled with the
  pull request title. Merge commits and rebase merging are turned off.
- Pull requests merge by themselves once the required checks pass (auto-merge, D30). Dependabot pull requests get
  auto-merge from `.github/workflows/dependabot-auto-merge.yml`. An external contributor's pull request is merged by
  `.github/workflows/merge-approved.yml`, which starts after reviews and checks, once the maintainer approved its
  newest commit and all checks pass (D39). A commit pushed after the approval needs a new one, and withdrawing the
  approval stops the merge. The release pull request merges the same way, or an agent merges it after a
  review (D40, D41).
- Before an agent merges a pull request or turns on its auto-merge, it posts the review that was done as a pull request
  review of type "comment". The review starts with "Automated review" and lists the findings and what was fixed, or
  says that nothing was found. It is never worded as the maintainer's own review, and a review that did not happen is
  never posted (D43).
- Never expose a secret: no tokens, keys, passwords, `.env` contents, private repository names, local paths or
  private contact data in code, tests, docs, commits, issues, pull requests or pasted logs. Test data uses made-up
  values. If you find a secret, do not repeat it anywhere; report it privately as [SECURITY.md](SECURITY.md)
  describes.

## Releases

Releases run from one pull request (D27), kept up to date by
[release-please](https://github.com/googleapis/release-please) in `.github/workflows/release-please.yml`:

1. Every merged `feat:` or `fix:` pull request updates the open "chore: release x.y.z" pull request: the next
   `version` in `pyproject.toml` and `uv.lock`, the new section in `CHANGELOG.md` and the README's Action example
   (between the `x-release-please` markers). `feat:` raises the minor version, `fix:` the patch version. The same
   workflow also starts the required checks (`ci.yml`, `self-check.yml`) on the release branch, so they never wait
   for a workflow approval.
2. An agent reviews the release pull request (the version and the changelog match what was merged since the last
   release) and squash-merges it once every check on its newest commit is green and release-please is done with the
   newest commit on `main` (D41). The maintainer's approval is the other way: `.github/workflows/merge-approved.yml`
   then merges it under the same conditions (D40), and a change after the approval needs a new one. Then release-please
   creates the tag `vX.Y.Z` on the merge commit and publishes the GitHub release with the notes. Nothing is
   published by hand.
3. The same workflow then starts `.github/workflows/release.yml` on the new tag (a tag or a release created by a
   workflow starts no workflow itself). It refuses a tag that differs from `version`, runs the tests,
   publishes to [PyPI](https://pypi.org/project/pq-readiness/) with trusted publishing (no token), then checks that
   `uvx pq-readiness` installs the new version on Linux, Windows and, when a runner is free, macOS (D28).
   When GitHub cancels the macOS check because no runner was free, the release starts
   `.github/workflows/retry-macos.yml`, which starts the check again, up to five tries in total (D42). A check that
   ran and failed is not retried.
   Finally it updates `Formula/pq-readiness.rb` in
   [FarukValjevac/homebrew-tap](https://github.com/FarukValjevac/homebrew-tap), automatically regenerating its Python
   `resource` blocks while excluding dependencies supplied by Homebrew formulae. It commits the formula only when
   it changes, then verifies `brew install` and the installed version on Linux. No manual resource update is needed.

The Marketplace listing is the one manual step, and it is optional for a release: after the release is published,
the maintainer edits it on GitHub and ticks "Publish this Action to the GitHub Marketplace". GitHub documents only
the web flow
([Publishing actions in GitHub Marketplace](https://docs.github.com/en/actions/how-tos/create-and-publish-actions/publish-in-github-marketplace)),
there is no API for it, and publishing needs the maintainer's two-factor sign-in and accepted Marketplace terms, so a
workflow cannot do it. Until the box is ticked, a release is on PyPI and Homebrew but not shown as the listing's
latest version.

The version has one source: `version` in `pyproject.toml`. Only the release pull request changes it, together with
`uv.lock` and `.release-please-manifest.json` (a test checks that the three agree), and the tag is created on that
pull request's merge commit, so a tag cannot disagree with the version. `pq_readiness.__version__` and
`pq-readiness --version` read the installed package's metadata. Taking the version from the tag at build time
(`hatch-vcs`) was considered and not chosen: the Homebrew formula would need extra build dependencies, and
release-please keeps the version in a file anyway.

Agents never merge the release pull request on a red or running check, and never push a tag or publish a release by
hand. If the release workflow did not start, run it by hand on the tag (Actions, Release, "Run workflow", use
workflow from: the tag). The repository setting "Allow GitHub Actions to create and approve pull requests" must be
on, or release-please cannot open its pull request.

PyPI never accepts the same version twice. A fix after a release is a new version, never a moved tag. The one
exception: if the workflow refused the tag because it differs from `version`, nothing was published. Then delete the
GitHub release and the tag (`gh release delete v1.4.0 --yes`, `git push origin :refs/tags/v1.4.0`,
`git tag -d v1.4.0`) and publish the release again on the merged version commit.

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

## Maintainers

[@FarukValjevac](https://github.com/FarukValjevac) maintains pq-readiness: he decides the direction and the
interfaces, reviews and approves every pull request and merges it, publishes releases and owns the repository
settings (D37). His agents merge the "chore: release x.y.z" pull request once it is reviewed and green (D41).

## Reporting issues

[Open an issue](https://github.com/FarukValjevac/pq-readiness/issues/new/choose) and pick a form:

- **Bug report**: the version (`pq-readiness --version`), the command, the domain or a minimal copy of the scanned
  file, what happened and what you expected.
- **Wrong deadline**: the deadline shown, what is wrong, and its primary source.
- **New deadline**: what changes, the date, the primary source and the fix.

Security problems go through private reporting, not a public issue: see [SECURITY.md](SECURITY.md).
