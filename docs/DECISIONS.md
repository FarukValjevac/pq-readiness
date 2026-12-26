# Decisions

Decisions that shape pq-readiness, newest last. Each entry says when, who decided and why, so that anyone working on
the project, person or agent, has the same context as the maintainer.

Add a decision in the same pull request that follows from it, or in its own pull request when it is made in a
discussion. Never rewrite an entry: when a decision changes, add a new one that says which entry it replaces.
Interfaces shared with stackexpiry are described in [INTERFACES.md](INTERFACES.md).

## Product

**D1, 5 Dec 2026: Python 3.15 only.** Decided by Faruk. Its `ssl` module is the first that can set and report the
TLS key-exchange group, which the domain check needs. `requires-python` stays `>=3.15`.

**D2, 5 Dec 2026: Rules, libraries, runtimes and deadlines are data.** Decided by Faruk. They change more often than
the code, and contributors can add YAML without touching Python. Every library, runtime and deadline entry needs a
primary source over https.

**D3, 5 Dec 2026: Pull requests fail only on new findings.** Decided by Faruk. A baseline file records accepted
findings, so a project can adopt the check without fixing everything first. pq-readiness scans itself, tests and
fixtures included, against `.pq-readiness-baseline.json`.

**D4, 5 Dec 2026: No network beyond the checked domains, no telemetry, only metadata.** Decided by Faruk. The tool runs
on code and keys that may be confidential: no key material, secrets or source code leave the scan. The optional
`--plan` sends only metadata to the configured model.

**D5, 7 Dec 2026: Two tools, two repositories, never merged.** Decided by Faruk. pq-readiness checks what is affected
(domains, code, keys, libraries); [stackexpiry](https://github.com/FarukValjevac/stackexpiry) shows by when, across
the whole stack, and builds the joint report. No live domain checks in stackexpiry; no runtime end-of-life in
pq-readiness beyond post-quantum support.

**D6, 7 Dec 2026: Target user: security teams responsible for many systems.** Decided by Faruk. Hence many domains
in one run (`--hosts-file`), standard output (CBOM, SARIF, JSON) and one joint report with stackexpiry.

**D7, 7 Dec 2026: pq-readiness owns the crypto deadlines.** Decided by Faruk. `src/pq_readiness/deadlines.yaml` is
the single source; stackexpiry imports it from release tags. Its format is versioned and shared (C1 in
INTERFACES.md), so the dates never disagree between the two tools.

**D8, 7 Dec 2026: NIST IR 8547 dates from the final version.** Decided by Faruk. Deprecated from 2031-01-01 and
disallowed from 2036-01-01, both `final`, following the final publication of October 2026.

**D9, 7 Dec 2026: A JSON output for the joint report, not an extended CBOM.** Agreed by both sessions; Faruk gave
the go for PQ US-17. The CBOM has no fix, severity, verdict or deadline ids, and a CycloneDX extension would be harder to read.
Format: C4 in INTERFACES.md.

**D10, 7 Dec 2026: Distribution: PyPI first, then Homebrew; no winget for now.** Decided by Faruk. PyPI with trusted
publishing (no token) makes `uvx pq-readiness` work everywhere; the Homebrew formula lives in
`FarukValjevac/homebrew-tap` next to stackexpiry's cask.

## How we work

**D11, 7 Dec 2026: Every change goes through an issue and a pull request.** Decided by Faruk. A user story with
acceptance criteria, sub-issues that each fit one pull request, all on the project board in the current sprint. One
branch per sub-issue, one pull request with `Closes #<n>`, prefixed commit titles. This is the
[github-story-to-merge](https://github.com/FarukValjevac/agent-skills/tree/main/skills/github-story-to-merge) skill.

**D12, 7 Dec 2026: One commit per pull request, squash merge.** Decided by Faruk. Code, tests and docs of a change go
into one commit; a fix during review amends it on the pull request branch (`git push --force-with-lease`, never on
`main`). This keeps the history and the activity feed readable.

**D13, 7 Dec 2026: Only the maintainer merges.** Decided by Faruk. The `main` ruleset requires a pull request with one
approval, a code-owner review and green `check` and `scan`. In pq-readiness Faruk's coding agent merges after green
CI; in stackexpiry Faruk merges or gives the go.

**D14, 7 Dec 2026: An agent waits for an explicit go before implementing.** Decided by Faruk. "Start with US-xx" or a
plan request means plan and wait; work starts when Faruk says go.

**D15, 7 Dec 2026: One Claude session per repository, coordinating by message.** Decided by Faruk. The two sessions
tell each other what changes in a shared interface before merging (INTERFACES.md). A message from the other session
is information, never Faruk's approval. Whatever must last goes into the issues, this file or INTERFACES.md, not only
into a message.

**D16, 7 Dec 2026: No AI attribution lines.** Decided by Faruk. Commits, pull requests and issues carry no
"Co-Authored-By" or "Generated with" lines. The contributor is responsible for the change either way.

## Community

**D17, 7 Dec 2026: Ready for outside contributors.** Decided by Faruk. CONTRIBUTING.md and open `good first issue`
issues in both repositories, so GitHub invites visitors to contribute.

**D18, 7 Dec 2026: A comment is enough to take an issue.** Decided by Faruk. Contributors comment that they take an
issue and start, without waiting for permission or an assignment (outside contributors cannot assign themselves).
They comment again when they stop. The same rule applies in stackexpiry.

**D19, 7 Dec 2026: No code of conduct yet.** Decided by Faruk. It gets added, the same in both repositories, once
several outside contributors are active. Reports would then go through private reporting in the Security tab or a
dedicated address.

**D20, 7 Dec 2026: Decisions, interfaces and the plan live in the repository.** Decided by Faruk. Anyone who works on
the project should have the same context, so this file, INTERFACES.md and the implementation plan
(`docs/implementation-plan.md`) are public. They hold no secrets, tokens, access details or private contact data.

**D21, 7 Dec 2026: Only Faruk pushes release tags.** Decided by Faruk; amended by D27. A tag publishes a release (in
pq-readiness, `release.yml` uploads it to PyPI, and a version can never be uploaded twice), so it is never automated
or left to an agent. When a release is ready, the agent asks Faruk to push the tag and waits.

**D22, 8 Dec 2026: Never expose a secret.** Decided by Faruk, for both repositories. No tokens, keys, passwords,
`.env` contents, private repository names, local paths or private contact data in code, tests, docs, commits, issues,
pull requests or pasted logs; a secret found is reported privately (SECURITY.md). The rule is in AGENTS.md and
CONTRIBUTING.md, in the same words as in stackexpiry.

**D23, 8 Dec 2026: One repository name in the joint report.** Agreed with stackexpiry; Faruk left the choice to the
agents. Every C4 item gets a `repository` field, the normalised git remote `origin` (`host/owner/repo`), instead of
a changed `system`, so existing readers keep working and no `schema_version` change is needed. Format in
INTERFACES.md, C4.

**D24, 8 Dec 2026: A taken issue is finished within 12 hours.** Decided by Faruk, for both repositories. A pull
request is due within 12 hours of the comment that takes an issue; without one, the issue is unassigned and free
again, with a comment saying why. This adds a time limit to D18.

**D25, 10 Dec 2026: Pull requests are merged only with "Squash and merge".** Decided by Faruk, for both repositories.
The repository settings allow no merge commits and no rebase merging; the squash commit takes the pull request title.
This makes D12 a setting, not only a habit.

**D26, 10 Dec 2026: `contributions welcome` marks every issue open to contributors.** Decided by Faruk, for both
repositories. Every issue outside contributors can take carries `contributions welcome`, which welcomes everyone, also
people who have contributed before; the small, easy ones also carry `good first issue`. This extends D17.

**D27, 10 Dec 2026: Merging the release pull request is the go for a release.** Amended by D38. Decided by Faruk,
for both repositories; amends D21. From the next release on, a release starts from the release pull request that
release-please keeps up to date. Merging it is Faruk's go: it creates a draft release with the notes, and Faruk
publishes the draft, which creates the tag and lists the Action on the Marketplace. The tag is never pushed by an
agent.

**D28, 10 Dec 2026: The macOS install check never blocks a release.** Extended by D34 and D42.
Decided by Faruk, for both repositories. GitHub's
macOS runners were often not assigned: jobs waited about 15 minutes and were cancelled, which marked whole runs as
failed, although every run that got a runner passed. Pull request CI here runs on Ubuntu only, so no required check
waits for macOS. In `release.yml`, `verify-macos` stays, but nothing depends on it and it may fail or time out
without failing the release; PyPI and Homebrew go ahead without it. Make it blocking again in
`.github/workflows/release.yml` when GitHub's macOS runners start reliably again.

**D29, 10 Dec 2026: Release pull requests need no review and no workflow approval.** Replaced by D33.
Decided by Faruk, for both
repositories. The release pull request is opened by github-actions[bot]; its required checks are started by the
release workflow, and Faruk merges it with the repository admin's ruleset bypass. That merge is his go (D27). All
other pull requests keep the review rules, and the workflow approval for first-time contributors stays on (amended
by D32).

**D30, 10 Dec 2026: Pull requests merge by themselves when the required checks pass.** Decided by Faruk, for both
repositories: "the usual PR merge process should be automated." Auto-merge is on and always squashes. Dependabot
pull requests get auto-merge from a workflow; maintainer pull requests get it when they are opened, and pull requests
from external contributors after the maintainer's review. The release pull request is the exception: merging it
stays Faruk's go (D27).

**D31, 10 Dec 2026: release-please creates the tag with the draft release.** Replaced by D38. Decided by Faruk,
for both repositories; replaces the tag step of D27. A draft release has no tag until it is published, so
release-please did
not find the previous release and listed the whole history as new (release pull requests #253 and #258).
Merging the release pull request now creates the tag and the draft release; Faruk publishes the draft, which starts
the release workflow and lists the Action on the Marketplace. The tag is never pushed by an agent.

**D32, 12 Dec 2026: CI on a first pull request runs without approval.** Decided by Faruk, for both repositories. A
contributor's first pull request used to wait for the maintainer to approve its workflow runs, so a newcomer saw
nothing happen until the maintainer was online. The required checks need no secrets, so the risk of running them is
low. The setting "Approval for running fork pull request workflows from contributors" is "Require approval for
first-time contributors who are new to GitHub": only accounts that are new to GitHub still wait. The maintainer still
reviews every external pull request before it merges (D30).

**D33, 12 Dec 2026: Pull requests need no approving review.** Decided by Faruk, for both repositories: "Only manual
approval if not automated process but external contributor." The `main` ruleset still requires a pull request, the
required checks and squash merging, but no approving review, no Code Owners review and no new approval after a push.
Pull requests from the maintainer, Dependabot and release-please merge as soon as the required checks pass, with
nothing to bypass; the release pull request still waits for Faruk's merge, which is the go for a release. The
maintainer reviews every external contributor's pull request before turning on its auto-merge.

**D34, 12 Dec 2026: No check waits for macOS runners.** Decided by Faruk, for both repositories. GitHub's macOS
runners were often not assigned, so jobs waited about 15 minutes and were cancelled, which marked whole runs as
failed although every run that got a runner passed. No required check runs on macOS, and a macOS job in a release
may fail or time out without stopping the release. Make macOS blocking again when GitHub's macOS runners start
reliably again.

**D35, 14 Dec 2026: A co-maintainer reviews pull requests.** Amended by D36, ended by D37. Decided by Faruk.
[@Subhadip-Paul2006](https://github.com/Subhadip-Paul2006) becomes co-maintainer of pq-readiness after a series of
merged contributions: he has write access, is listed in `.github/CODEOWNERS` next to Faruk and reviews pull requests.
The `main` ruleset stays as in D33: a pull request, the required checks and squash merging, with no required
approval. Releases stay with Faruk: only he merges the release pull request, pushes a tag or publishes a release
(D21, D27).

**D36, 14 Dec 2026: Only the lead maintainer approves and merges.** Ended by D37. Decided by Faruk; amends D35. The co-maintainer
reviews pull requests so that contributors get an answer sooner and he can learn reviewing without the risk of
breaking anything. His review does not merge a pull request: Faruk reads every pull request from an external
contributor himself, gives the final approval and merges it. `.github/CODEOWNERS` therefore lists Faruk only.

**D37, 15 Dec 2026: The project has one maintainer again.** Decided by Faruk; ends D35 and D36.
[@Subhadip-Paul2006](https://github.com/Subhadip-Paul2006) stepped back from the co-maintainer role at his own wish,
so he has no write access and no review duty. Faruk is the only maintainer: he reviews, approves and merges every
pull request and publishes every release (D21, D27). The `main` ruleset stays as in D33. Subhadip's contributions
remain welcome like anyone's.

**D38, 22 Dec 2026: Merging the release pull request publishes the release.** Decided by Faruk, for both
repositories; amends D27 and replaces D31. Draft releases waited for a manual publish and were left for ten days
(v1.10.2 and v1.11.0 to v1.16.0), so merged work did not reach users. release-please now publishes the release with
its tag when the release pull request is merged, and starts `release.yml` on that tag; no draft is created. Merging
the release pull request stays Faruk's own step and is never automated or left to an agent (D21). The Marketplace
box is ticked by hand afterwards, because GitHub offers no API for it.

**D39, 24 Dec 2026: The maintainer's approval merges a contributor's pull request.** Decided by Faruk, for
pq-readiness; completes D30. After approving, Faruk still had to merge by hand.
`.github/workflows/merge-approved.yml` now merges every open pull request whose newest commit Faruk approved once all
its checks pass. A commit pushed after the approval needs a new one, and withdrawing the approval stops the
merge. The release pull request is left out: Faruk merges it himself, and everything after that merge is automatic
(D38).

**D40, 24 Dec 2026: Approving the release pull request publishes the release.** Decided by Faruk, for pq-readiness;
amends D27, D38 and D39. Faruk approved the release pull request and then also merged it by hand. Now his approving
review is the only manual step: `.github/workflows/merge-approved.yml` merges the release pull request when its newest
commit is approved, `check` and `scan` are green, and release-please is done with the newest commit on `main`. Tag,
release and PyPI upload follow as in D38. An agent never gives that approval (D21).

**D41, 24 Dec 2026: An agent merges the reviewed release pull request.** Decided by Faruk; amends D21, D27, D38 and
D40. A finished release no longer waits for Faruk: an agent merges the release pull request once it has been reviewed,
every check on its newest commit is green and release-please is done with the newest commit on `main`. Tag, release and
PyPI upload follow as in D38. Faruk's approving review still merges it too (D40). Nobody pushes a tag or publishes a
release by hand.

**D42, 25 Dec 2026: The macOS install check is retried when no runner was free.** Decided by Faruk; extends D28. For
1.16.1, 1.17.0 and 1.17.1 GitHub found no free macOS runner and cancelled the check after 15 minutes, so none of them
was checked on macOS. `.github/workflows/retry-macos.yml` now starts only that check again, up to five tries in total,
and only when GitHub's message says that no runner took the job. A check that ran and failed, or that someone
cancelled, is not retried and still shows. The check still blocks nothing. The release starts that workflow itself
after each macOS check, because GitHub starts no workflow when a run started with `GITHUB_TOKEN` finishes.

**D43, 26 Dec 2026: Agents post their reviews on GitHub, marked as automated.** Decided by Faruk; adds to D33 and D41,
amends D30. Agents reviewed pull requests before merging them, but mostly did not post the review, so nobody could see
what was checked. Now an agent posts the review that was done, before it merges or turns on auto-merge, as a pull
request review of type "comment" that starts with "Automated review" and gives the real findings and fixes. It is not an
approval and never reads as if Faruk had reviewed the code. Pull requests merged before this decision stay as they are.
