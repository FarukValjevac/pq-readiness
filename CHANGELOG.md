# Changelog

## [1.17.2](https://github.com/FarukValjevac/pq-readiness/compare/v1.17.1...v1.17.2) (2026-12-26)


### Documentation

* say that agents post their reviews on GitHub ([#362](https://github.com/FarukValjevac/pq-readiness/issues/362)) ([f73895e](https://github.com/FarukValjevac/pq-readiness/commit/f73895e5689ce5062b74729f2f191e5a25afdb67))

## [1.17.1](https://github.com/FarukValjevac/pq-readiness/compare/v1.17.0...v1.17.1) (2026-12-24)


### Bug Fixes

* find npm libraries installed under an alias ([#357](https://github.com/FarukValjevac/pq-readiness/issues/357)) ([499c675](https://github.com/FarukValjevac/pq-readiness/commit/499c675990e04e2e32f05c3a6ffe07c539e7293a))
* recognize pinned requirements with extras ([#344](https://github.com/FarukValjevac/pq-readiness/issues/344)) ([8c30326](https://github.com/FarukValjevac/pq-readiness/commit/8c30326fc5f16f38f3be1e001e16ea3ce43d8bb8))
* report a JWK with an unusable name as unreadable ([#356](https://github.com/FarukValjevac/pq-readiness/issues/356)) ([2368000](https://github.com/FarukValjevac/pq-readiness/commit/2368000a4cc80e44e7f47655745317ef08158b19))

## [1.17.0](https://github.com/FarukValjevac/pq-readiness/compare/v1.16.1...v1.17.0) (2026-12-24)


### Features

* show scan progress in the terminal ([#353](https://github.com/FarukValjevac/pq-readiness/issues/353)) ([1eb5142](https://github.com/FarukValjevac/pq-readiness/commit/1eb51420fb8b298b8690bc1435e4e38159b84954))


### Bug Fixes

* keep the run going on an unexpected plan answer ([#352](https://github.com/FarukValjevac/pq-readiness/issues/352)) ([6f91648](https://github.com/FarukValjevac/pq-readiness/commit/6f9164881081d387705e4839b65b2ff05cda39f5))
* report a malformed JWK as unreadable ([#350](https://github.com/FarukValjevac/pq-readiness/issues/350)) ([613ef88](https://github.com/FarukValjevac/pq-readiness/commit/613ef8862dd0582a5e30785f330038adb2139e9f))

## [1.16.1](https://github.com/FarukValjevac/pq-readiness/compare/v1.16.0...v1.16.1) (2026-12-24)


### Bug Fixes

* detect npm workspace and v1 lockfile dependencies ([#341](https://github.com/FarukValjevac/pq-readiness/issues/341)) ([625cafe](https://github.com/FarukValjevac/pq-readiness/commit/625cafe2030c8a9681de3c0902d9de7ebeafc357))
* keep domain scan running after invalid hostnames ([#342](https://github.com/FarukValjevac/pq-readiness/issues/342)) ([57e0a58](https://github.com/FarukValjevac/pq-readiness/commit/57e0a58668c5aaa5ef8f4f0be0e051de41c39e36))
* return usage errors for invalid baseline and rules files ([#343](https://github.com/FarukValjevac/pq-readiness/issues/343)) ([bd3cf1f](https://github.com/FarukValjevac/pq-readiness/commit/bd3cf1f498ad9836a5d8889f8458cdcab098a865))


### Documentation

* let an agent merge the reviewed release pull request ([#346](https://github.com/FarukValjevac/pq-readiness/issues/346)) ([dc96fd0](https://github.com/FarukValjevac/pq-readiness/commit/dc96fd08c1b89b089fa5841cc7387bc9ac022a72))

## [1.16.0](https://github.com/FarukValjevac/pq-readiness/compare/v1.15.1...v1.16.0) (2026-12-22)


### Features

* color domain verdicts in the terminal ([#325](https://github.com/FarukValjevac/pq-readiness/issues/325)) ([1e5d280](https://github.com/FarukValjevac/pq-readiness/commit/1e5d28066ee07ff3ba3f255f86514405fe3e7aae))


### Bug Fixes

* detect classical key exchange in C and C++ ([#324](https://github.com/FarukValjevac/pq-readiness/issues/324)) ([cf14557](https://github.com/FarukValjevac/pq-readiness/commit/cf14557c5bfd1956bf28689b91630daf7a21b8eb))

## [1.15.1](https://github.com/FarukValjevac/pq-readiness/compare/v1.15.0...v1.15.1) (2026-12-22)


### Bug Fixes

* detect legacy TLS versions in C and C++ ([#319](https://github.com/FarukValjevac/pq-readiness/issues/319)) ([2635f31](https://github.com/FarukValjevac/pq-readiness/commit/2635f317338ee0354bf3b2c77903525638658c0a))
* detect legacy TLS versions in database and Envoy configs ([#323](https://github.com/FarukValjevac/pq-readiness/issues/323)) ([39f1144](https://github.com/FarukValjevac/pq-readiness/commit/39f1144a7bedb6e544dbb49921f9956b27f7d0ab))
* detect legacy TLS versions in Rust ([#322](https://github.com/FarukValjevac/pq-readiness/issues/322)) ([bf10a7e](https://github.com/FarukValjevac/pq-readiness/commit/bf10a7ed5e18aca574ed3af8adb8cf650ae48f70))

## [1.15.0](https://github.com/FarukValjevac/pq-readiness/compare/v1.14.0...v1.15.0) (2026-12-17)


### Features

* detect additional code signing tools ([#317](https://github.com/FarukValjevac/pq-readiness/issues/317)) ([61a4cbc](https://github.com/FarukValjevac/pq-readiness/commit/61a4cbc17b0dd3d8c9ed0de9611a8ef14f011196))
* scan Scala and Groovy files with Java rules ([e0ec344](https://github.com/FarukValjevac/pq-readiness/commit/e0ec344ef895adefe5f4c42583eaff9a62596dfc))
* scan Scala and Groovy files with the Java rules ([#316](https://github.com/FarukValjevac/pq-readiness/issues/316)) ([e0ec344](https://github.com/FarukValjevac/pq-readiness/commit/e0ec344ef895adefe5f4c42583eaff9a62596dfc))

## [1.14.0](https://github.com/FarukValjevac/pq-readiness/compare/v1.13.3...v1.14.0) (2026-12-17)


### Features

* detect classical key exchange in Rust ([#307](https://github.com/FarukValjevac/pq-readiness/issues/307)) ([0a1216e](https://github.com/FarukValjevac/pq-readiness/commit/0a1216e3b4dac29cd6bb2f0c61aaf9b8b3e55ee6))
* detect Ruby and PHP JWTs without an expiry ([#308](https://github.com/FarukValjevac/pq-readiness/issues/308)) ([e9c7f54](https://github.com/FarukValjevac/pq-readiness/commit/e9c7f5431a7fd8e6f465274782b1918547e5f1b2))

## [1.13.3](https://github.com/FarukValjevac/pq-readiness/compare/v1.13.2...v1.13.3) (2026-12-15)


### Documentation

* the project has one maintainer again ([#305](https://github.com/FarukValjevac/pq-readiness/issues/305)) ([b1481a9](https://github.com/FarukValjevac/pq-readiness/commit/b1481a9788de65877d725bb0dc2c627769e19975))

## [1.13.2](https://github.com/FarukValjevac/pq-readiness/compare/v1.13.1...v1.13.2) (2026-12-14)


### Documentation

* add a co-maintainer who reviews pull requests ([#300](https://github.com/FarukValjevac/pq-readiness/issues/300)) ([40bd480](https://github.com/FarukValjevac/pq-readiness/commit/40bd480357d7ef7be900037a68968babf7a658fd)), closes [#299](https://github.com/FarukValjevac/pq-readiness/issues/299)
* only the lead maintainer approves and merges ([#303](https://github.com/FarukValjevac/pq-readiness/issues/303)) ([936b170](https://github.com/FarukValjevac/pq-readiness/commit/936b170773096712643c9ee6d185b48c66819aba)), closes [#302](https://github.com/FarukValjevac/pq-readiness/issues/302)

## [1.13.1](https://github.com/FarukValjevac/pq-readiness/compare/v1.13.0...v1.13.1) (2026-12-14)


### Bug Fixes

* align repository inventory output columns ([#297](https://github.com/FarukValjevac/pq-readiness/issues/297)) ([56906ea](https://github.com/FarukValjevac/pq-readiness/commit/56906ea95e0c5ac897ab5fb819982aebe6e86e46))

## [1.13.0](https://github.com/FarukValjevac/pq-readiness/compare/v1.12.0...v1.13.0) (2026-12-14)


### Features

* detect classical key exchange in Ruby and PHP ([#293](https://github.com/FarukValjevac/pq-readiness/issues/293)) ([63b38e8](https://github.com/FarukValjevac/pq-readiness/commit/63b38e8d383882427d1e919535f0164a36863489))
* find classical key exchange in Ruby and PHP ([63b38e8](https://github.com/FarukValjevac/pq-readiness/commit/63b38e8d383882427d1e919535f0164a36863489))
* scan Pipenv lockfiles for crypto dependencies ([#294](https://github.com/FarukValjevac/pq-readiness/issues/294)) ([11e63fb](https://github.com/FarukValjevac/pq-readiness/commit/11e63fb8df0a13e24a3e56fa8288d080744e2c60))
* style repository scan findings by severity ([#295](https://github.com/FarukValjevac/pq-readiness/issues/295)) ([b9e1b6b](https://github.com/FarukValjevac/pq-readiness/commit/b9e1b6b121a6d23f2e08a1b83cd88e1ce232d29f))

## [1.12.0](https://github.com/FarukValjevac/pq-readiness/compare/v1.11.0...v1.12.0) (2026-12-14)


### Features

* detect Apache and HAProxy TLS settings ([#290](https://github.com/FarukValjevac/pq-readiness/issues/290)) ([7ec78ec](https://github.com/FarukValjevac/pq-readiness/commit/7ec78ecada282cdc26b3b04fb5ab10f847717d9b))
* detect classical key APIs in Swift ([#291](https://github.com/FarukValjevac/pq-readiness/issues/291)) ([9e019ab](https://github.com/FarukValjevac/pq-readiness/commit/9e019abd3e608f67e467de0a656c3d357631059d))
* read Bun text lockfiles ([#289](https://github.com/FarukValjevac/pq-readiness/issues/289)) ([039309f](https://github.com/FarukValjevac/pq-readiness/commit/039309f66d4a4dd54f9d734d51116488320737a1))

## [1.11.0](https://github.com/FarukValjevac/pq-readiness/compare/v1.10.3...v1.11.0) (2026-12-13)


### Features

* summarize repo scan results in the terminal ([#288](https://github.com/FarukValjevac/pq-readiness/issues/288)) ([95e7594](https://github.com/FarukValjevac/pq-readiness/commit/95e7594aed278b5818ec602c5c8fbd1b26bacc17))


### Bug Fixes

* find TLS 1.0 to 1.2 settings in Ruby and PHP ([#284](https://github.com/FarukValjevac/pq-readiness/issues/284)) ([3798c9a](https://github.com/FarukValjevac/pq-readiness/commit/3798c9aa5b54472fb8fdbb2f9973c3172cbc976e))


### Documentation

* remove the per-language lines from the README ([#287](https://github.com/FarukValjevac/pq-readiness/issues/287)) ([cda4864](https://github.com/FarukValjevac/pq-readiness/commit/cda48649f1aa73b6b5f540161ec395592de0bcd7)), closes [#286](https://github.com/FarukValjevac/pq-readiness/issues/286)

## [1.10.3](https://github.com/FarukValjevac/pq-readiness/compare/v1.10.2...v1.10.3) (2026-12-12)


### Bug Fixes

* detect OpenSSL key generation in C and C++ ([#282](https://github.com/FarukValjevac/pq-readiness/issues/282)) ([bfb6683](https://github.com/FarukValjevac/pq-readiness/commit/bfb668371f9e3ac312de843946278a2911131e1a))

## [1.10.2](https://github.com/FarukValjevac/pq-readiness/compare/v1.10.1...v1.10.2) (2026-12-12)


### Bug Fixes

* find JWT algorithms written as constants ([#279](https://github.com/FarukValjevac/pq-readiness/issues/279)) ([c2f15cc](https://github.com/FarukValjevac/pq-readiness/commit/c2f15ccbc1444c31822aa38a304a1f08d720dc38))

## [1.10.1](https://github.com/FarukValjevac/pq-readiness/compare/v1.10.0...v1.10.1) (2026-12-12)


### Bug Fixes

* find classical ssh-keygen in more file types ([#275](https://github.com/FarukValjevac/pq-readiness/issues/275)) ([a25a179](https://github.com/FarukValjevac/pq-readiness/commit/a25a179102e60f8d0abae71c554f41dd7c62ee93))
* find legacy TLS in Java and Kotlin SSLContext ([#276](https://github.com/FarukValjevac/pq-readiness/issues/276)) ([8e02fdd](https://github.com/FarukValjevac/pq-readiness/commit/8e02fddc8b922640bd8cfbdb4331968167dfd967))


### Documentation

* explain built-in rule format ([#273](https://github.com/FarukValjevac/pq-readiness/issues/273)) ([801880b](https://github.com/FarukValjevac/pq-readiness/commit/801880b73c60592b578d508058bfb404293b7589))
* merge pull requests without an approving review ([#272](https://github.com/FarukValjevac/pq-readiness/issues/272)) ([9cfe8f2](https://github.com/FarukValjevac/pq-readiness/commit/9cfe8f2c4f555373c0c32f50eb9061298a2ebb69)), closes [#270](https://github.com/FarukValjevac/pq-readiness/issues/270)
* run CI on a first pull request without approval ([#269](https://github.com/FarukValjevac/pq-readiness/issues/269)) ([5f1bb63](https://github.com/FarukValjevac/pq-readiness/commit/5f1bb638faa4ad1a3c8e529e047b749de39f743f)), closes [#268](https://github.com/FarukValjevac/pq-readiness/issues/268)

## [1.10.0](https://github.com/FarukValjevac/pq-readiness/compare/v1.9.0...v1.10.0) (2026-12-10)

No changes to the tool. Releases are now prepared by one release pull request (release-please).

### Documentation

* keep publishing to the Marketplace a manual step ([#249](https://github.com/FarukValjevac/pq-readiness/issues/249))
* merge release pull requests without review or workflow approval ([#255](https://github.com/FarukValjevac/pq-readiness/issues/255))

## 1.9.0 (2026-12-10)

- Rust: RSA and EC key generation in `*.rs` files (`rsa`, `openssl` and `ring` crates) is now found by the key
  rules.
- Terminal output: section headings in bold when the output is a terminal. `--no-color` (or `NO_COLOR`) keeps it
  plain; output to a pipe or a file stays plain text as before. The JSON report, exit codes and stderr lines are
  unchanged.
- An explicit output path in a folder that does not exist yet now creates the folder instead of failing.

## 1.8.0 (2026-12-09)

- Joint report JSON: two new optional item fields for matching on stable ids. `purl` is the package URL of a
  library (as in the CBOM), and `runtime_id` the runtime's endoflife.date id (`go`, `nodejs`, `dotnet`, `openssl`,
  or `java`). Both are `null` on other items; `schema_version` stays 1.
- CBOM: a library without a version in its lockfile gets a purl without `@?`.
- README: link to the Action's GitHub Marketplace listing.

## 1.7.0 (2026-12-08)

- Ruby and PHP: RSA and EC key generation in `*.rb` (`OpenSSL::PKey`) and `*.php` (`openssl_pkey_new`, phpseclib)
  files, and the lockfiles `Gemfile.lock` and `composer.lock`, with `jwt` and `firebase/php-jwt` in the catalogue.
- Fewer false positives: PEM private keys used for TLS are no longer also reported as SSH keys, and certificate or
  CRL validity is no longer reported as a long-lived token. Both were found by testing on public repositories.

## 1.6.0 (2026-12-08)

Completes the minimum complete product (v1.0) planned with stackexpiry.

- `repo --exclude GLOB` (repeatable) leaves paths out of a scan, for code rules, keys, libraries and runtimes alike;
  the Action has an `exclude` input (one glob per line). Same option and input in stackexpiry.
- Reports show when each deadline was last verified: "verified on YYYY-MM-DD" (contributed by Shubham Mohite).
- Releases no longer hold the Homebrew update for GitHub's macOS runner; macOS is still checked.
- Docs: the joint example workflow is linked from the README, and contributors finish a taken issue within 12 hours.

## 1.5.0 (2026-12-08)

- With Homebrew: `brew install FarukValjevac/tap/pq-readiness` (macOS, Linux). Each release updates the formula.
- `--json` items carry `repository`, the git remote `origin` as `host/owner/repo`, so stackexpiry's joint report
  lists a repository once (`docs/INTERFACES.md`, C4). `null` for domains and without `origin`.
- A monthly check opens an issue for each deadline not verified for 90 days or whose source fails or redirects.
- Docs: the minimum complete product (v1.0) in the implementation plan, the test on three public repositories in
  `docs/approach.md`, and the rule never to expose a secret.

## 1.4.0 (2026-12-07)

- On PyPI: run it with `uvx pq-readiness` or install it with `uv tool install pq-readiness` or
  `pipx install pq-readiness`. Each release tag publishes to PyPI through trusted publishing.
- `--json FILE` for `domain` and `repo`: one item per key exchange, certificate chain, finding, library, runtime and
  key file, with the verdict, the fix and the ids of the deadlines that apply. The format is shared with
  [stackexpiry](https://github.com/FarukValjevac/stackexpiry), whose `report` puts these results on its timeline
  (see `docs/INTERFACES.md`).
- `--hosts-file FILE` checks many domains in one run (one per line, `#` comments allowed), several at a time, with
  one combined report. Duplicates are checked once.
- `pq-readiness --version` reports the installed version (it was fixed at 1.1.0 in the v1.2.0 and v1.3.0 tags).
- `docs/DECISIONS.md`, `docs/INTERFACES.md` and the implementation plan are in the repository; CONTRIBUTING explains
  how to take an issue.

## 1.3.0 (2026-12-07)

- The NIST deadlines follow the final NIST IR 8547 (October 2026): quantum-vulnerable public-key algorithms of every
  key size are deprecated from 2031-01-01 (the draft only covered 112-bit keys) and disallowed from 2036-01-01
  (previously 2035-01-01). Both are now `final`.
- `deadlines.yaml` has a versioned format shared with [stackexpiry](https://github.com/FarukValjevac/stackexpiry),
  which imports it: `schema_version: 1`, and every entry has `kind` (distrust, deprecation, disallowed) and
  `last_verified`. A JSON schema (`deadlines.schema.json`) ships next to it and is checked in CI.
- CONTRIBUTING.md explains how to add or fix a deadline.
- The GitHub Action uses `astral-sh/setup-uv@v7` and `github/codeql-action/upload-sarif@v4`.
- The v1.3.0 release tag was published with the version still set to 1.1.0, so `pq-readiness --version` prints
  1.1.0 for that tag; versions installed from `main` after it print 1.3.0.

## 1.2.0 (2026-12-07)

- README points to stackexpiry: pq-readiness checks what is affected, stackexpiry shows by when.
- CONTRIBUTING.md, SECURITY.md (private vulnerability reporting), issue forms for bugs and deadlines, AGENTS.md for
  coding agents.
- Dependabot, CodeQL and dependency review on every pull request.
- No change to the tool itself; its version still reported 1.1.0.

## 1.1.0 (2026-12-06)

- Keys and certificates stored in a codebase (PEM, DER, OpenSSH, JWK) are inventoried with kind, algorithm, size and
  expiry; a private key fails the check. Only metadata is reported, never key material.
- Rules for long-lived and non-expiring tokens, code and commit signing (Git, cosign, jarsigner, signtool, apksigner)
  and SSH settings (`KexAlgorithms` without a post-quantum hybrid, host keys, `ssh-keygen`).
- Lockfiles of Go, Rust, pnpm, Yarn and Gradle.
- The library catalogue covers Go and Rust and more Python, Java and .NET libraries, each with a source and a review
  date; jose (6.1.0) and pycryptodome (4.2.0) are now post-quantum capable.
- Runtime versions (Go, Node.js, Java, .NET, OpenSSL) are checked for ML-KEM / ML-DSA support.
- Every library and runtime that needs action names the version to upgrade to or the replacement, with its source.
- Crypto agility: each finding is marked hard-coded or configurable, TLS and SSH key-exchange lists are checked for a
  hybrid offered first with a classical fallback, and reports and the CBOM show agility indicators.
- `PQ_READINESS_OUT` collects every run in a dated folder.

## 0.3.0 (2026-12-05)

- Upcoming deadlines: published dates (Chrome's P-256 CA distrust on 2027-03-15, NIST IR 8547 draft 2031/2035) in a
  data file, matched against certificates and code findings, with days left and the fix.
- New verdict "ready, action needed by DATE" for domains that are ready today but hit a deadline within `--horizon`
  days (default 365); exit code 1.

## 0.2.0 (2026-12-05)

- Both commands write a Markdown report with the same layout on every run.
- Generated files go into `reports/` (or `--out DIR`), which ignores itself in Git; `--cbom`, `--sarif` and `--plan`
  work without a file name.
- README: usage step by step.

## 0.1.0 (2026-12-05)

First release.

- `pq-readiness domain`: TLS version and negotiated key-exchange group (hybrid post-quantum detection), certificate
  chain analysis, verdict per domain (ready, partly ready, not ready), Markdown report.
- `pq-readiness repo`: rule-based scan for RSA, ECDSA, ECDH, classical JWT algorithms, TLS settings and SSH keys;
  crypto libraries from npm, Python, Maven and NuGet lockfiles; findings ranked by urgency with fixes.
- Outputs: CycloneDX 1.6 CBOM, SARIF 2.1.0, migration plan by a local or OpenAI-compatible model with grounding check.
- Baseline file so checks fail only on new findings; composite GitHub Action.
