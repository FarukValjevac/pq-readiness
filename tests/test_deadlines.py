from datetime import UTC, date, datetime

import pytest

from pq_readiness.certs import CertificateInfo
from pq_readiness.deadlines import KINDS, load, parse, upcoming_for_algorithm, upcoming_for_certificates

TODAY = date(2026, 12, 5)
EXPIRES = datetime(2028, 1, 1, tzinfo=UTC)


def cert(key_type: str, detail: str, ca: bool) -> CertificateInfo:
    return CertificateInfo("x", "y", key_type, detail, "sig", EXPIRES, ca)


def test_deadlines_load_sorted_with_sources() -> None:
    deadlines = load()
    assert deadlines[0].id == "chrome-p256-ca" and deadlines[0].date == date(2027, 3, 15)
    assert all(d.source.startswith("https://") for d in deadlines)


def test_chrome_deadline_applies_to_p256_ca_keys_only() -> None:
    def ids(certs: list[CertificateInfo]) -> list[str]:
        return [d.id for d, _ in upcoming_for_certificates(certs, TODAY)]

    assert "chrome-p256-ca" in ids([cert("ECDSA", "P-256", False), cert("ECDSA", "P-256", True)])
    assert "chrome-p256-ca" not in ids([cert("ECDSA", "P-256", False)])  # leaf key only
    assert "chrome-p256-ca" not in ids([cert("ECDSA", "P-384", True)])


def test_past_deadlines_are_ignored() -> None:
    assert not upcoming_for_certificates([cert("ECDSA", "P-256", True)], date(2040, 1, 1))


def test_code_algorithms_get_the_nist_deadline() -> None:
    ids = ["nist-ir-8547-deprecated", "nist-ir-8547-disallowed"]
    assert [d.id for d in upcoming_for_algorithm("RSA", TODAY)] == ids
    assert [d.id for d in upcoming_for_algorithm("RSA", date(2031, 6, 1))] == ["nist-ir-8547-disallowed"]
    assert upcoming_for_algorithm("TLS", TODAY) == []


ENTRY = """
  - id: example
    title: Example
    date: 2030-01-01
    status: final
    kind: distrust
    fix: Do it.
    source: https://example.com/
    last_verified: 2026-12-07
"""


def test_every_deadline_is_versioned_with_a_kind_and_a_verification_date() -> None:
    for d in load():
        assert d.kind in KINDS and d.last_verified <= date.today()


def test_parse_accepts_unknown_fields_and_rejects_unknown_versions() -> None:
    [d] = parse("schema_version: 1\ndeadlines:" + ENTRY + "    region: eu\n")
    assert (d.kind, d.last_verified) == ("distrust", date(2026, 12, 7))
    for text in ["schema_version: 2\ndeadlines:" + ENTRY, "deadlines:" + ENTRY, ENTRY]:
        with pytest.raises(ValueError, match="schema_version"):
            parse(text)


@pytest.mark.parametrize("change", [("kind: distrust", "kind: sunset"), ("    last_verified: 2026-12-07\n", "")])
def test_parse_needs_a_kind_and_last_verified(change: tuple[str, str]) -> None:
    with pytest.raises(ValueError, match="kind"):
        parse("schema_version: 1\ndeadlines:" + ENTRY.replace(*change))
