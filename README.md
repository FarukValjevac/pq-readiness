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
| `pq-readiness domain HOST [HOST …]` | Show the TLS version and negotiated key-exchange group of each domain, whether it is post-quantum, and each certificate in the chain (key type, curve or size, signature algorithm, expiry). Exit code 1 if any host is not post-quantum or unreachable. |
| `pq-readiness repo [PATH]` | Find cryptography and crypto libraries in a codebase (not implemented yet) |

## Development

```sh
uv run ruff check && uv run ruff format --check && uv run mypy && uv run pytest
```
