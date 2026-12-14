# Approach

How pq-readiness measures post-quantum readiness, why it classifies results the way it does, how the tool was
validated, and where its results stop being reliable.

## 1. Problem

A cryptographically relevant quantum computer breaks RSA and elliptic-curve cryptography (Shor's algorithm), which
together protect almost every key exchange and signature on the internet. NIST published the replacement standards
in August 2024: **ML-KEM** for key establishment (FIPS 203) and **ML-DSA** / **SLH-DSA** for signatures
(FIPS 204, 205). In December 2026 Amazon, Anthropic, Apple, Cloudflare, Google, Microsoft, OpenAI and Oracle jointly
urged organisations to accelerate the migration.

Two observations make the problem urgent before such a computer exists:

- **Harvest now, decrypt later.** Encrypted traffic can be recorded today and decrypted once the key exchange is
  broken. Whatever must stay confidential longer than the migration takes is already at risk.
- **Mosca's inequality.** If *x* is how long data must stay secret, *y* how long the migration takes and *z* the time
  until a quantum attack is practical, the data is exposed when *x + y > z*. *y* is mostly unknown until a team knows
  where its cryptography is.

So the first measurable question is not "which algorithm?" but **"where is cryptography used, and how exposed is each
use?"** That is the cryptography inventory every migration guide starts with.

## 2. Research questions

1. Does a given endpoint already negotiate a post-quantum key exchange?
2. On which classical algorithms does its certificate chain depend?
3. Where does a codebase use classical public-key cryptography, directly or through its dependencies?
4. In which order should the findings be addressed?

## 3. Method

### 3.1 Domains: active TLS measurement

One TLS handshake per domain, from the machine running the tool. The client offers its groups in this order:
`X25519MLKEM768, SecP256r1MLKEM768, SecP384r1MLKEM1024, MLKEM768, MLKEM1024, x25519, secp256r1, secp384r1, …`.
Because post-quantum groups are offered first, a server that supports them will normally select one; the server's
choice is therefore a direct measurement of what it prefers. The negotiated group is read from the TLS stack itself
(Python 3.15 `SSLSocket.group()`; fallback `openssl s_client`, OpenSSL ≥ 3.5). Both paths were cross-checked on the
same hosts and returned identical groups and chains.

The presented certificate chain is parsed with the `cryptography` library: key type, curve or size, signature
algorithm, expiry, CA flag.

### 3.2 Code: rule-based static analysis

Source and configuration files are matched line by line against versioned rules (YAML). Each rule states the
algorithm, an urgency category, a severity and a concrete fix. Dependency, build and binary files are skipped.
Every rule has at least one matching and one non-matching test case, and a fixture application must produce exactly
the expected findings.

For Swift, the key rules recognize classical [Security key type attributes](https://developer.apple.com/documentation/security/item-attribute-keys-and-values)
and [CryptoKit](https://developer.apple.com/documentation/cryptokit) signing and key agreement constructors.
These are source-level inventory signals, not proof that an application executes the operation.

### 3.3 Keys and certificates stored in the code

Files are read for PEM blocks, DER-encoded keys and certificates, OpenSSH public and private keys and JWK / JWKS
documents. Each key is described by kind (private key, public key, certificate), algorithm, size or curve and, for
certificates, expiry, and matched against the published deadlines. Only this metadata is kept: no key bytes and no
fingerprints of private keys appear in any output. A private key in a repository is a leak and fails the check.
Signing setups (Git commit signing, cosign, jarsigner, signtool, apksigner), SSH host-key and key-exchange settings
and token lifetimes are found by rules (3.2).

### 3.4 Dependencies and runtimes

Lockfiles of npm packages (npm, pnpm, Yarn, Bun's text lockfile), Python (uv, Poetry, Pipenv, pip),
Maven and Gradle, NuGet, Go and Rust are parsed and
compared with a curated catalogue of crypto libraries: classical-only, post-quantum from a given version, or
post-quantum libraries. Every entry names its source (release notes, changelog, tags or the published artifact) and
the catalogue carries the date it was reviewed; a library that needs action comes with the version to upgrade to or
the replacement.

Runtime versions the project pins or allows (Go, Node.js, Java, .NET, OpenSSL) are compared with the first release
whose standard library has ML-KEM and ML-DSA. Each threshold was checked in the runtime's own repository: the ML-KEM
source files exist at the release tag and not at the one before (Go 1.24, Java 24, .NET 10), or the release notes
announce them (OpenSSL 3.5.0, Node.js 24.7.0).

### 3.5 Crypto agility

Each code finding is classified from its own line: **hard-coded** when the algorithm is named in a literal or in the
API that is called, **configurable** when it is read from configuration (environment, settings, injected values) or the
finding is itself a configuration setting, and **unknown** otherwise. Key-exchange lists in TLS and SSH settings are
checked for a hybrid group offered first and a classical fallback. The report shows three indicators with their
meaning and next step (share of hard-coded uses, spread across files and algorithms, key-exchange settings) and
deliberately no combined score, so every number can be traced back to findings.

## 4. Classification

| Verdict | Rule | Rationale |
| --- | --- | --- |
| ready | post-quantum or hybrid group, TLS 1.3, verified chain | the harvest-now threat to recorded traffic is addressed |
| partly ready | pre-standard Kyber draft, TLS 1.2, or an unverified chain | intent is visible, but the protection is outdated or unverifiable |
| not ready | classical group | recorded traffic is exposed |

A second, time-based axis sits on top of the verdict: **published deadlines** (`deadlines.yaml`). A domain that is
ready today but whose chain is affected by a deadline within the horizon (default 365 days) becomes **ready, action
needed by DATE**. This separates today's exposure from changes that are already scheduled: on 15 March 2027 Chrome
stops trusting CA keys on ECDSA P-256, and NIST IR 8547 (final, October 2026) deprecates
quantum-vulnerable public-key algorithms of every key size after 2030 and disallows them after 2035 (dates in the
file: 2031-01-01 and 2036-01-01).

Certificates do not change the verdict. A forged certificate only helps an attacker in real time, after a quantum
computer exists, and browsers don't accept post-quantum certificates yet, so every public chain is classical today.
They are reported so that long-lived CA keys can be planned for.

Code findings are ranked by the same logic: **key exchange** (exposed today) → **long-lived keys** → **certificates**
→ **signatures** (only forgeable in the future) → **protocol settings**; then by severity.

## 5. Validation

- 229 automated tests without network access: key and certificate files in PEM, DER, OpenSSH and JWK form,
  runtime detection, agility classification,
  group classification, both TLS parsers, certificate analysis on
  generated RSA 2048, P-256, P-384 and Ed25519 certificates, every rule, lockfile fixtures, baseline fingerprints,
  grounding of migration plans.
- Live tests (`PQ_NETWORK_TESTS=1`) against public hosts.
- Output formats are validated against their official schemas: CycloneDX 1.6 (strict validator) and SARIF 2.1.0
  (OASIS schema).
- The GitHub Action was tested on its own repository: an unrelated pull request passed against the baseline; a
  pull request adding an `RS256` token failed with exactly one new finding.
- Migration plans from a local 3B model (qwen2.5-coder) are checked automatically: cited ids must exist, high-severity
  items must be covered.

## 6. Example measurement (5 December 2026)

Twelve domains, measured from Vienna with pq-readiness 0.3.0:

| Domain | Key exchange | Verdict |
| --- | --- | --- |
| www.microsoft.com, www.apple.com, www.amazon.com, www.oesterreich.gv.at, www.bundeskanzleramt.gv.at | X25519MLKEM768 | ready |
| www.faruk-valjevac.at, www.google.com, cloudflare.com | X25519MLKEM768 | ready, action needed by 2027-03-15 (P-256 intermediate CA) |
| github.com, www.orf.at, www.derstandard.at, www.wien.gv.at | classical | not ready (github.com's chain also has a P-256 CA) |

Eight of twelve domains already use a hybrid post-quantum key exchange, but three of those eight, and four of the
twelve chains overall, depend on a P-256 CA key that Chrome plans to distrust in about 100 days. A check of today's
state alone would have called them finished. All twelve certificate chains are classical (ECDSA or RSA), as expected. Scans of seven of the author's application
repositories found no direct cryptography in code: in typical application code, the exposure sits in the hosting
(TLS termination) and in dependencies (one classical-only library, `node-forge`), not in the code itself. Two
open-source JWT libraries, by contrast, show 60 and 96 occurrences of classical signatures and key handling.

### Tested on three public repositories (8 December 2026)

pq-readiness 1.4.0 on shallow clones of the default branch, without a baseline:

| Repository | Language | Commit | Code findings | Stored keys and certificates |
| --- | --- | --- | --- | --- |
| [go-gitea/gitea](https://github.com/go-gitea/gitea) | Go | 2e31599 | 52 | 10 (6 private) |
| [parse-community/parse-server](https://github.com/parse-community/parse-server) | Node.js | 3403fb2 | 50 | 7 (1 private) |
| [mitmproxy/mitmproxy](https://github.com/mitmproxy/mitmproxy) | Python | ea51194 | 27 | 132 (26 private) |

Most findings are correct: RS256 as the default JWT and OIDC signing algorithm, RSA and ECDSA key generation for
certificates and signing keys, classical TLS groups and SSH host keys in configuration, and test keys and
certificates stored in the repository. Many sit in tests and fixtures, which is what a baseline (or a future
`--exclude`) is for. Two kinds of false positive were found and are open:

- PEM private keys used for TLS are also reported as SSH keys ([#177](https://github.com/FarukValjevac/pq-readiness/issues/177)).
- Certificate and CRL validity (`CA_EXPIRY = timedelta(days=10 * 365)`) is reported as a long-lived token
  ([#178](https://github.com/FarukValjevac/pq-readiness/issues/178)).

## 7. Threats to validity

- **Single vantage point.** One handshake from one network; CDNs and load balancers can answer differently by region
  or edge. Repeat measurements from other locations for strong claims.
- **Client influence.** The result shows what the server chooses when post-quantum groups are offered; it does not
  prove every client gets them.
- **Stored keys only.** The key inventory sees keys and certificates that are in the repository; keys held in a
  KMS, an HSM, a secret store or CI variables are only visible through the rules that name their use.
- **One line of context.** Agility is judged from the finding's line; configuration read a few lines earlier is
  reported as unknown, never guessed.
- **Pattern matching.** Static rules can miss indirect use (configuration loaded at runtime, cryptography inside
  dependencies) and can match comments or tests. The baseline mechanism exists to accept known, harmless matches.
- **Catalogue currency.** Library support for ML-KEM / ML-DSA changes quickly; the catalogue reflects December 2026.
- **LLM output.** Migration plans are suggestions. Grounding checks catch invented or missing items, not wrong advice.

## 8. Reproducibility

```sh
uv tool install git+https://github.com/FarukValjevac/pq-readiness@v0.1.0
pq-readiness domain <domains> --cbom     # reports/domains-report.md and domains.cbom.json
pq-readiness repo <path> --cbom --sarif # reports/<folder>-report.md, .cbom.json and .sarif
```

Python 3.15, OpenSSL 3.5 or newer. Results include the TLS stack used (`via python` or `via openssl`).

## References

- NIST FIPS 203 (ML-KEM), FIPS 204 (ML-DSA), FIPS 205 (SLH-DSA), August 2024.
- IETF draft "Post-quantum hybrid ECDHE-MLKEM key agreement for TLS 1.3" (X25519MLKEM768).
- M. Mosca, "Cybersecurity in an era with quantum computers: will we be ready?", IEEE Security & Privacy, 2018.
- Joint statement on post-quantum cryptography, 2 December 2026 (openai.com/index/joint-statement-post-quantum-cryptography).
- CycloneDX 1.6 CBOM specification; OASIS SARIF 2.1.0.
