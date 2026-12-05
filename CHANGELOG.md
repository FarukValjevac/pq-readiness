# Changelog

## 0.1.0 (2026-12-05)

First release.

- `pq-readiness domain`: TLS version and negotiated key-exchange group (hybrid post-quantum detection), certificate
  chain analysis, verdict per domain (ready, partly ready, not ready), Markdown report.
- `pq-readiness repo`: rule-based scan for RSA, ECDSA, ECDH, classical JWT algorithms, TLS settings and SSH keys;
  crypto libraries from npm, Python, Maven and NuGet lockfiles; findings ranked by urgency with fixes.
- Outputs: CycloneDX 1.6 CBOM, SARIF 2.1.0, migration plan by a local or OpenAI-compatible model with grounding check.
- Baseline file so checks fail only on new findings; composite GitHub Action.
