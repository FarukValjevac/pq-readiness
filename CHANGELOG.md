# Changelog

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
