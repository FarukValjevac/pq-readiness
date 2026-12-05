# pq-readiness

Check domains and codebases for post-quantum readiness: does TLS use a post-quantum key exchange, what do the
certificates depend on, and where does the code use cryptography that has to change.

> Work in progress. The commands exist, the checks are being built.

## Requirements

- [uv](https://docs.astral.sh/uv/)
- Python 3.15 (uv installs it if needed). 3.15 is the first Python whose `ssl` module can request and report
  TLS key-exchange groups, which the domain check relies on.

## Setup

```sh
uv sync
uv run pq-readiness --help
```

## Commands

| Command | What it does |
| --- | --- |
| `pq-readiness domain HOST [HOST …] [--markdown FILE] [--cbom FILE]` | Check each domain's TLS key exchange and certificate chain and give a verdict: ready, partly ready or not ready. `--markdown` also writes the report as Markdown. |
| `pq-readiness repo [PATH] [--rules FILE] [--cbom FILE] [--sarif FILE]` | Find cryptography in code (JWT algorithms, RSA/ECDSA/ECDH, TLS settings, SSH keys) and crypto libraries in npm, Python, Maven and NuGet lockfiles. Exit code 1 if anything needs action. |

### How a domain is judged

- **Ready**: the TLS 1.3 key exchange is post-quantum (for example the hybrid `X25519MLKEM768`) and the certificate chain verifies.
- **Partly ready**: post-quantum key exchange, but an outdated Kyber draft, TLS 1.2, or a chain that doesn't verify.
- **Not ready**: a classical key exchange (`x25519`, `secp256r1`, …). Traffic recorded today could be decrypted later.

Certificates are listed with key type, curve or size, signature algorithm and expiry. Today's web certificates are
all quantum-vulnerable, because browsers don't accept post-quantum (ML-DSA) certificates yet, so they are reported
as a note and don't change the verdict.

### Example

```
$ pq-readiness domain www.faruk-valjevac.at github.com
www.faruk-valjevac.at:443  READY
  TLS     TLSv1.3  X25519MLKEM768  (hybrid post-quantum)  via python
  cert   leaf   www.faruk-valjevac.at  ECDSA P-256  ecdsa-with-SHA256  expires 2027-02-27 (84 days)  quantum-vulnerable
  …
github.com:443  NOT READY
  TLS     TLSv1.3  x25519  (classical)  via python
  …
  - Key exchange x25519 is classical: traffic recorded today could be decrypted later. Enable a hybrid group such as X25519MLKEM768.
```

### Exit codes

| Code | Meaning |
| --- | --- |
| 0 | All domains are ready |
| 1 | At least one domain is partly ready or not ready |
| 2 | Wrong usage |
| 3 | At least one domain could not be checked |

## Development

```sh
uv run ruff check && uv run ruff format --check && uv run mypy && uv run pytest
```

Both commands write a [CycloneDX 1.6 CBOM](https://cyclonedx.org/capabilities/cbom/) with `--cbom FILE`: the standard format for a cryptography inventory.

`repo --sarif FILE` writes SARIF 2.1.0, which GitHub code scanning shows as alerts.

Repo findings are grouped by urgency: key exchange first (recorded traffic can be decrypted later), then long-lived keys, certificates, signatures and protocol settings. Each finding shows its fix.

## GitHub Action

```yaml
- uses: actions/checkout@v4
- uses: FarukValjevac/pq-readiness@v0.1.0
  with:
    path: .                  # folder to scan
    upload-sarif: "true"     # show findings in GitHub code scanning (public repos or GitHub Advanced Security)
    fail-on-findings: "true"
    baseline: .pq-readiness-baseline.json   # optional: only new findings fail
```

Accept the current state once with `pq-readiness repo . --write-baseline .pq-readiness-baseline.json` and commit the
file. From then on a pull request fails only when it adds new non-quantum-safe cryptography.

## Migration plan (optional, needs a model)

`pq-readiness repo . --plan plan.md` sends the inventory (rule, algorithm, file and line, never the code itself) to an
OpenAI-compatible model and writes a step-by-step migration plan. Default: a local model in Ollama.

| Variable | Default |
| --- | --- |
| `PQ_LLM_BASE_URL` | `http://localhost:11434/v1` (Ollama) |
| `PQ_LLM_MODEL` | `qwen2.5-coder:3b` |
| `PQ_LLM_API_KEY` | empty (set it for hosted APIs) |

The plan is checked automatically: every id it cites must exist in the inventory and every high-severity item must be covered. If not, pq-readiness appends a coverage note listing what the model missed or invented.
