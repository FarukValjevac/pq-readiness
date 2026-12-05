import json
from pathlib import Path

import jsonschema

from pq_readiness.libraries import find_libraries
from pq_readiness.rules import load_rules
from pq_readiness.sarif import build_sarif
from pq_readiness.scanner import scan

HERE = Path(__file__).parent


def test_sarif_validates_against_the_official_schema() -> None:
    sarif = build_sarif(
        scan(HERE / "fixtures" / "sample-app", load_rules()), find_libraries(HERE / "fixtures" / "lockfiles")
    )
    schema = json.loads((HERE / "schemas" / "sarif-schema-2.1.0.json").read_text())
    jsonschema.validate(sarif, schema)
    results = sarif["runs"][0]["results"]
    assert {r["ruleId"] for r in results} >= {"rsa-keygen", "jwt-rsa", "library-classical-only", "library-upgrade"}
    assert all(r["locations"][0]["physicalLocation"]["region"]["startLine"] >= 1 for r in results)
