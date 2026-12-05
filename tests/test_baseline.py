from pathlib import Path

from pq_readiness import baseline
from pq_readiness.rules import load_rules
from pq_readiness.scanner import scan


def test_baseline_ignores_moved_lines_but_catches_new_findings(tmp_path: Path) -> None:
    app = tmp_path / "app"
    app.mkdir()
    (app / "auth.py").write_text('jwt.encode(p, k, algorithm="RS256")\n')
    rules = load_rules()
    base = tmp_path / "baseline.json"
    baseline.write(base, scan(app, rules), [])
    known = baseline.read(base)

    (app / "auth.py").write_text('# moved down\njwt.encode(p, k, algorithm="RS256")\n')
    assert all(baseline.fingerprint(f) in known for f in scan(app, rules))

    (app / "auth.py").write_text('jwt.encode(p, k, algorithm="RS256")\njwt.encode(p, k, algorithm="ES256")\n')
    assert [f.rule.id for f in scan(app, rules) if baseline.fingerprint(f) not in known] == ["jwt-ecdsa"]
