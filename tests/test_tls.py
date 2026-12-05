import pytest

from pq_readiness.tls import GroupKind, ProbeError, ProbeResult, classify_group, parse_target


@pytest.mark.parametrize(
    ("name", "kind"),
    [
        ("X25519MLKEM768", GroupKind.HYBRID_PQ),
        ("SecP256r1MLKEM768", GroupKind.HYBRID_PQ),
        ("SecP384r1MLKEM1024", GroupKind.HYBRID_PQ),
        ("MLKEM1024", GroupKind.PQ),
        ("X25519Kyber768Draft00", GroupKind.PRE_STANDARD_PQ),
        ("x25519", GroupKind.CLASSICAL),
        ("secp256r1", GroupKind.CLASSICAL),
        ("brainpoolP256r1tls13", GroupKind.CLASSICAL),
        ("ffdhe2048", GroupKind.CLASSICAL),
        (None, GroupKind.UNKNOWN),
        ("something-new", GroupKind.UNKNOWN),
    ],
)
def test_classify_group(name: str | None, kind: GroupKind) -> None:
    assert classify_group(name) is kind


def test_only_real_pq_groups_count_as_post_quantum() -> None:
    def result(group: str) -> ProbeResult:
        return ProbeResult("h", 443, "TLSv1.3", group, None, True, "python")

    assert result("X25519MLKEM768").post_quantum
    assert result("MLKEM768").post_quantum
    assert not result("X25519Kyber768Draft00").post_quantum  # pre-standard drafts are being retired
    assert not result("x25519").post_quantum


@pytest.mark.parametrize(
    ("target", "expected"),
    [
        ("example.com", ("example.com", 443)),
        ("example.com:8443", ("example.com", 8443)),
        ("https://example.com/path?q=1", ("example.com", 443)),
        ("[2001:db8::1]:8443", ("2001:db8::1", 8443)),
    ],
)
def test_parse_target(target: str, expected: tuple[str, int]) -> None:
    assert parse_target(target) == expected


@pytest.mark.parametrize("target", ["", "example.com:abc"])
def test_parse_target_rejects_bad_input(target: str) -> None:
    with pytest.raises(ProbeError):
        parse_target(target)
