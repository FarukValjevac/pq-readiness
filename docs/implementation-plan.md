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

Latest release: v1.4.0 (7 Dec 2026), on PyPI (`uvx pq-readiness`, checked on Linux, macOS and Windows), with
`--json` and `--hosts-file` for the joint report. Open: PQ US-19 ([#121](https://github.com/FarukValjevac/pq-readiness/issues/121), outside contributors), and the
stories for the minimum complete product below.

## Minimum complete product (v1.0)

The two tools are complete for v1.0 when a security team can run both on a schedule and get one timeline with date,
source and fix for every finding. Everything else stays under "Later".

Together:

- An example workflow runs both tools on a schedule and builds the joint report. One copy, in stackexpiry's README;
  pq-readiness's README links to it.
- A repository has the same name in both tools (C4), settled through the INTERFACES process.
- The same `--exclude` and the same Action input names (C7).
- Crypto deadlines checked every month, and reports show when each was last verified ([PQ US-18](https://github.com/FarukValjevac/pq-readiness/issues/154)).

stackexpiry:

- Runtimes and CI runner images (done).
- AI model IDs ([SE US-16](https://github.com/FarukValjevac/stackexpiry/issues/134)).
- A fix line for every finding (SE US-12).
- GitHub Action (SE US-13).
- `--exclude`, same as pq-readiness.
- Tested on three real public repositories, false positives noted.
- Homebrew and `go install` (done); winget after Microsoft's approval.

pq-readiness:

- Domains, code, CBOM, SARIF, baseline and Action (done).
- JSON output and many domains in one run (`--json`, `--hosts-file`) (done, v1.4.0).
- PyPI (done, v1.4.0).
- Homebrew ([PQ US-16](https://github.com/FarukValjevac/pq-readiness/issues/150)).
- `--exclude` ([#129](https://github.com/FarukValjevac/pq-readiness/issues/129)).
- Tested on three real public repositories, false positives noted.

After v1.0, under "Later": cloud runtimes, API sunsets, the public report, OpenSSF Scorecard and badge.

## Next stories, in order

Each story has its sub-issues and acceptance criteria on GitHub.

1. [PQ US-24](https://github.com/FarukValjevac/pq-readiness/issues/165) Minimum complete product (v1.0): this section, the README link to the joint example
   workflow, and the release that completes v1.0. It closes last.
2. [PQ US-18](https://github.com/FarukValjevac/pq-readiness/issues/154) Keep the deadlines fresh: a monthly check opens a `data` issue for each entry whose
   `last_verified` is older than 90 days or whose source fails or redirects; reports show "verified on DATE".
3. [PQ US-16](https://github.com/FarukValjevac/pq-readiness/issues/150) Install with Homebrew: `Formula/pq-readiness.rb` in
   [FarukValjevac/homebrew-tap](https://github.com/FarukValjevac/homebrew-tap), on `python@3.15`, updated by the
   release workflow; stackexpiry hears about the tap change first (C5).
4. [PQ US-21](https://github.com/FarukValjevac/pq-readiness/issues/157) Leave folders out of a scan: `--exclude` (#129, taken by a contributor) and an `exclude`
   input for the Action, its name agreed with stackexpiry (C7).
5. [PQ US-22](https://github.com/FarukValjevac/pq-readiness/issues/159) One name per repository in the joint report: agreed with stackexpiry through INTERFACES.md
   (C4), then written by `repo --json`.
6. [PQ US-23](https://github.com/FarukValjevac/pq-readiness/issues/162) Tested on three real repositories: false positives fixed or filed, results in
   `docs/approach.md`.

## Later

- Code of conduct, once several outside contributors are active (D19).
- Re-check the case-study domains after Chrome's P-256 date and update the deadlines.
- Shared with stackexpiry after v1.0: the public report, OpenSSF Scorecard and badge.

## Risks

| Risk | Effect | Mitigation |
| --- | --- | --- |
| A format change breaks stackexpiry's import | Dates disappear there | `schema_version`, JSON schema in CI, stable ids, INTERFACES.md |
| A deadline's source changes (a vendor moves a date) | Wrong dates in both tools | `last_verified`, PQ US-18 checks sources monthly |
| Two tools are harder to explain | Users get half the picture | The same sentence in both READMEs, the joint report |
