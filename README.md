# pq-readiness

**Is your website, API or codebase ready for post-quantum cryptography?** pq-readiness checks domains and code and
tells you what has to change first.

## The problem

Every public-key algorithm on today's internet (RSA, ECDSA, ECDH, X25519) can be broken by a large enough quantum
computer. NIST standardised the replacements in 2024 (ML-KEM, ML-DSA), and in December 2026 the largest technology
companies jointly urged organisations to migrate as soon as possible.

The urgent part is the **key exchange**: traffic recorded today can be stored and decrypted later
("harvest now, decrypt later"). Every migration guide starts with the same step, **an inventory of where
cryptography is used**, and most teams don't have one. pq-readiness builds it in minutes:

1. **Domains**: does TLS negotiate a post-quantum key exchange? What does the certificate chain depend on?
2. **Code**: where are RSA, ECDSA, ECDH, classical JWT algorithms, TLS settings and SSH keys used?
3. **Dependencies**: which crypto libraries are classical-only, and which versions add ML-KEM / ML-DSA?

The method, the classification and its limits are described in [docs/approach.md](docs/approach.md).

## Quick start

Requires [uv](https://docs.astral.sh/uv/). Python 3.15 is installed automatically; it is the first Python whose
`ssl` module can request and report TLS key-exchange groups.

```sh
uv tool install git+https://github.com/FarukValjevac/pq-readiness@v0.1.0
pq-readiness domain www.example.com
pq-readiness repo ~/code/my-app
```

## How to use

### Check domains

```sh
pq-readiness domain www.faruk-valjevac.at github.com --markdown report.md --cbom domains.cbom.json
```

```
www.faruk-valjevac.at:443  READY
  TLS     TLSv1.3  X25519MLKEM768  (hybrid post-quantum)  via python
  cert   leaf   www.faruk-valjevac.at  ECDSA P-256  ecdsa-with-SHA256  expires 2027-02-27 (84 days)  quantum-vulnerable
  cert   CA     WE1  ECDSA P-256  ecdsa-with-SHA384  expires 2029-02-20 (807 days)  quantum-vulnerable
  - Key exchange X25519MLKEM768 is hybrid post-quantum.
  - Certificates use ECDSA P-256, ECDSA P-384 (quantum-vulnerable, as is all of today's web PKI); …

github.com:443  NOT READY
  TLS     TLSv1.3  x25519  (classical)  via python
  - Key exchange x25519 is classical: traffic recorded today could be decrypted later. Enable a hybrid group such as X25519MLKEM768.
```

| Verdict | Meaning |
| --- | --- |
| **ready** | TLS 1.3 with a post-quantum key exchange (e.g. `X25519MLKEM768`) and a verified certificate chain |
| **partly ready** | post-quantum key exchange, but a pre-standard Kyber draft, TLS 1.2 or an unverified chain |
| **not ready** | classical key exchange (`x25519`, `secp256r1`, …) |

Certificates are listed but don't change the verdict: browsers don't accept post-quantum certificates yet, so every
public certificate is still classical.

### Scan a codebase

```sh
pq-readiness repo ~/code/my-app --cbom inventory.cbom.json --sarif findings.sarif
```

```
1. Key exchange: recorded traffic can be decrypted later
  nginx.conf:3  [high] TLS key-exchange groups without ML-KEM (ECDH)
    ssl_ecdh_curve X25519:prime256v1;
    fix: Offer the hybrid group X25519MLKEM768 first (OpenSSL 3.5+, Go 1.24+, current browsers) …

2. Long-lived keys
  auth.py:4  [high] RSA key generation or use (RSA)
    …

Crypto libraries:
  npm    jsonwebtoken 9.0.2  classical-only  (package-lock.json) JWT with RSA/ECDSA/HMAC only
4 finding(s) in code, 1 of 1 crypto librar(ies) need action
```

Findings are grouped by urgency (key exchange, long-lived keys, certificates, signatures, protocol settings), each
with its fix. Lockfiles read: `package-lock.json`, `uv.lock`, `poetry.lock`, `requirements*.txt`, `pom.xml`,
`packages.lock.json`. Add your own rules with `--rules my-rules.yaml` (format in `src/pq_readiness/rules.py`).

### Outputs

| Option | Output |
| --- | --- |
| `domain … --markdown FILE` | the report as Markdown |
| `--cbom FILE` (both commands) | [CycloneDX 1.6 CBOM](https://cyclonedx.org/capabilities/cbom/), the standard format for a cryptography inventory |
| `repo … --sarif FILE` | SARIF 2.1.0 for GitHub code scanning |
| `repo … --plan FILE` | a migration plan written by an LLM (see below) |

### Only fail on new findings (baseline)

```sh
pq-readiness repo . --write-baseline .pq-readiness-baseline.json   # accept today's state once, commit the file
pq-readiness repo . --baseline .pq-readiness-baseline.json         # from now on, only new findings fail
```

Fingerprints ignore line numbers, so moving code around doesn't create "new" findings.

### Migration plan (optional)

`repo --plan plan.md` sends the inventory (rule, algorithm, file and line, never the code itself) to an
OpenAI-compatible model and writes a step-by-step plan. Every id the plan cites is checked against the inventory,
and every high-severity item must be covered; otherwise a coverage note is appended.

| Variable | Default |
| --- | --- |
| `PQ_LLM_BASE_URL` | `http://localhost:11434/v1` (local Ollama) |
| `PQ_LLM_MODEL` | `qwen2.5-coder:3b` |
| `PQ_LLM_API_KEY` | empty (set it for hosted APIs) |

### GitHub Action

```yaml
- uses: actions/checkout@v4
- uses: FarukValjevac/pq-readiness@v0.1.0
  with:
    path: .
    baseline: .pq-readiness-baseline.json   # optional: only new findings fail
    upload-sarif: "true"                    # needs code scanning (public repos or GitHub Advanced Security)
```

### Exit codes

| Code | `domain` | `repo` |
| --- | --- | --- |
| 0 | all domains ready | nothing needs action (or nothing new compared with the baseline) |
| 1 | a domain is partly ready or not ready | findings or libraries need action |
| 2 | wrong usage | wrong usage |
| 3 | a domain could not be checked | |

## Limits

- The domain check is one handshake from one place; a server behind several load balancers can answer differently.
- The code scan is pattern-based: fast and transparent, but it can miss indirect uses and flag comments.
- The library catalogue is curated by hand (reviewed December 2026); check release notes before relying on it.
- No network access except to the domains you check and, with `--plan`, the model endpoint you configure.

## Development

```sh
uv sync
uv run ruff check && uv run ruff format --check && uv run mypy && uv run pytest
PQ_NETWORK_TESTS=1 uv run pytest   # also run the live TLS tests
```

MIT licensed.
