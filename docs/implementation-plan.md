# pq-readiness: implementation plan

What comes next, in order. Decisions are in [DECISIONS.md](DECISIONS.md), the interfaces shared with stackexpiry in
[INTERFACES.md](INTERFACES.md). Finished stories leave this plan: they are in the
[closed user stories](https://github.com/FarukValjevac/pq-readiness/issues?q=label%3A%22User%20Story%22%20is%3Aclosed)
and in [CHANGELOG.md](../CHANGELOG.md).

## The problem

Every organisation that runs a website, an API or a backend has to move to post-quantum cryptography, and every
migration guide starts with the same step: **an inventory of where cryptography is used**. Most teams don't have
one. In December 2026, eight large tech companies jointly urged a fast move to the NIST post-quantum standards,
US agencies advise starting now, and Chrome plans to stop trusting P-256 CA keys from March 2027. Traffic recorded
today can be decrypted once its key exchange is broken ("harvest now, decrypt later"), so the TLS key exchange is
the most urgent part.

The existing options are enterprise products or one-off scripts. pq-readiness answers, in minutes and for free:

1. **Is this domain ready?** Does TLS negotiate a hybrid post-quantum key exchange (e.g. `X25519MLKEM768`)?
   What does the certificate chain depend on (RSA, P-256, P-384, Ed25519)?
2. **Where does this codebase use cryptography that has to change?** JWT algorithms, key generation, TLS settings,
   SSH keys, crypto libraries and whether their versions support ML-KEM / ML-DSA.
3. **What do we fix first?** Findings ranked by urgency, each with the concrete fix, as a standard inventory
   (CycloneDX CBOM) and as GitHub code-scanning alerts.

## The picture

Two tools, one story: **what is affected, and by when?**

| | pq-readiness | stackexpiry |
| --- | --- | --- |
| Question | What is affected? | By when must it change? |
| Looks at | Domains (TLS key exchange, certificate chains) and the cryptography in code (rules, keys, certificates, libraries, runtimes) | Projects and configuration: runtime versions, CI, AI models, crypto deadlines |
| Result | Inventory with verdicts, CBOM, SARIF, JSON | Timeline: each deadline with date, source and fix; the joint report |

Separate repositories, never merged (D5). They connect through one deadline format (C1) and through each other's
JSON output (C4). Target user: security teams responsible for many systems (D6). stackexpiry's own plan is in its
repository, `docs/implementation-plan.md`.

## How we work

- Every change: a story `[US-xx]` with sub-issues on the board, one branch and one pull request per sub-issue, one
  commit, green `check` and `scan`, squash merge, criteria ticked (D11, D12, D13).
- Story numbers across the two repositories carry their prefix: "PQ US-14", "SE US-07".
- A change to an interface follows [INTERFACES.md](INTERFACES.md#changing-an-interface).
- The README describes only what works today.

## Current state

Latest release: v1.3.0 (7 Dec 2026). `main` also has `--json` and `--hosts-file` (PQ US-17), not yet released.
In progress: PQ US-19 (#121, outside contributors: good first issues taken by the first contributor), PQ US-20
(#136, this file, DECISIONS.md and INTERFACES.md in the repository).

## Next stories, in order

### PQ US-18: Keep deadlines fresh

- A monthly workflow that opens a `data` issue for each `deadlines.yaml` entry whose `last_verified` is older than
  90 days, or whose `source` fails or redirects
- Reports show "verified on DATE" next to each deadline
- Acceptance: an entry with an old `last_verified` produces an issue; a current one does not

### PQ US-15: Publish to PyPI

- Release workflow on `v*` tags: build with uv, publish with PyPI trusted publishing (no stored token); the
  workflow refuses a tag that does not match `version` in `pyproject.toml`
- The maintainer sets up the trusted publisher on PyPI once
- README: `uvx pq-readiness` and `pipx install pq-readiness` as the main install, `uv tool install` from GitHub as
  the alternative
- Acceptance: `uvx pq-readiness --version` prints the release version on macOS, Linux and Windows

### PQ US-16: Homebrew formula

- `Formula/pq-readiness.rb` in [FarukValjevac/homebrew-tap](https://github.com/FarukValjevac/homebrew-tap), next to
  stackexpiry's cask, built from the PyPI release with Homebrew's `python@3.15`, updated by the release workflow
- C5: pq-readiness writes only its formula; stackexpiry hears about the pull request before the first change to the
  tap
- Acceptance: `brew install FarukValjevac/tap/pq-readiness` works on macOS and Linux

## Later

- Same name for a repository in both tools (a C4 change, agreed with stackexpiry first): today `repo --json` uses
  the path as given, stackexpiry's `--org` the clone URL, so one repository appears twice in the joint report.
- `--exclude` for `repo` (#129, taken by a contributor), so a scan of pq-readiness itself is not dominated by its
  test fixtures and rule files.
- Code of conduct, once several outside contributors are active (D19).
- Re-check the case-study domains after Chrome's P-256 date and update the deadlines.

## Risks

| Risk | Effect | Mitigation |
| --- | --- | --- |
| A format change breaks stackexpiry's import | Dates disappear there | `schema_version`, JSON schema in CI, stable ids, INTERFACES.md |
| A deadline's source changes (a vendor moves a date) | Wrong dates in both tools | `last_verified`, PQ US-18 checks sources monthly |
| Two tools are harder to explain | Users get half the picture | The same sentence in both READMEs, the joint report |
