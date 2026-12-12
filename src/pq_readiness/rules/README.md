# Built-in rules

Each `.yaml` file here is a list of rules, loaded and validated by `pq_readiness/rules.py`.

| Field | Required? | Meaning |
| --- | --- | --- |
| `id` | Yes | Unique, stable identifier in lowercase kebab-case (letters and digits separated by hyphens). |
| `title` | Yes | Human-readable description of what the rule detects. |
| `algorithm` | Yes | Name of the cryptographic algorithm associated with the finding. |
| `category` | Yes | One of `key-exchange`, `signature`, `certificate`, `key`, or `protocol`. |
| `severity` | Yes | Severity classification: `high`, `medium`, or `low`. |
| `patterns` | Yes | List of Python regular expressions; any matching pattern triggers the rule on that line. |
| `fix` | Yes | Suggested remediation or migration guidance. |
| `files` | No | List of filename glob filters, such as `*.py`; omit to apply to all text files eligible for scanning. |

For example, `jwt-ecdsa` from `jwt.yaml`:

```yaml
- id: jwt-ecdsa
  title: JWT signed with ECDSA (ES256/ES384/ES512)
  algorithm: ECDSA
  category: signature
  severity: medium
  files: ["*.py", "*.js", "*.ts", "*.java", "*.cs", "*.go", "*.kt", "*.rb", "*.php", "*.json", "*.yaml", "*.yml"]
  patterns: ['["'']ES(256|384|512)["'']']
  fix: Keep tokens short-lived and plan a move to ML-DSA signatures once your JWT library supports them; inventory the signing keys now.
```

Patterns are Python regular expressions matched line by line, so a single pattern cannot span two separate lines.
A rule's `id` must never change after release because reports and baselines refer to it.

Rules are matched line by line; keep patterns specific enough to avoid noise and add a positive and a negative
test case for every new rule in `tests/test_rules_builtin.py`.
