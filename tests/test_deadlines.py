from datetime import UTC, date, datetime

from pq_readiness.certs import CertificateInfo
from pq_readiness.deadlines import load, upcoming_for_algorithm, upcoming_for_certificates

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
