# Built-in rules

Each `.yaml` file here is a list of rules. The format is documented in `pq_readiness/rules.py`.
Rules are matched line by line; keep patterns specific enough to avoid noise and add a positive and a negative
test case for every new rule in `tests/test_rules_builtin.py`.
