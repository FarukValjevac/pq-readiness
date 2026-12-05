import os
import ssl

import pytest

from pq_readiness import tls
from pq_readiness.tls import GroupKind, ProbeError, ProbeResult, classify_group, parse_s_client, parse_target

S_CLIENT_TLS13 = """CONNECTED(00000003)
---
Peer signature type: ecdsa_secp256r1_sha256
Negotiated TLS1.3 group: X25519MLKEM768
---
New, TLSv1.3, Cipher is TLS_AES_256_GCM_SHA384
SSL-Session:
    Protocol  : TLSv1.3
    Cipher    : TLS_AES_256_GCM_SHA384
    Verify return code: 0 (ok)
"""

S_CLIENT_TLS12 = """CONNECTED(00000003)
Server Temp Key: ECDH, prime256v1, 256 bits
---
New, TLSv1.2, Cipher is ECDHE-RSA-AES128-GCM-SHA256
SSL-Session:
    Protocol  : TLSv1.2
    Cipher    : ECDHE-RSA-AES128-GCM-SHA256
"""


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


def test_parse_s_client_tls13() -> None:
    assert parse_s_client(S_CLIENT_TLS13) == ("TLSv1.3", "X25519MLKEM768", "TLS_AES_256_GCM_SHA384")


def test_parse_s_client_tls12_reads_temp_key() -> None:
    version, group, cipher = parse_s_client(S_CLIENT_TLS12)
    assert (version, cipher) == ("TLSv1.2", "ECDHE-RSA-AES128-GCM-SHA256")
    assert group == "ECDH"  # TLS 1.2 reports the key type only; classified as unknown, never as post-quantum


def test_preferred_groups_offer_post_quantum_first() -> None:
    kinds = [classify_group(g) for g in tls.PREFERRED_GROUPS]
    assert kinds[0] is GroupKind.HYBRID_PQ
    assert kinds.index(GroupKind.CLASSICAL) > max(i for i, k in enumerate(kinds) if k is not GroupKind.CLASSICAL)


def test_probe_without_any_capable_tls_stack_explains_what_to_install(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(tls, "python_supports_groups", lambda: False)
    monkeypatch.setattr(tls, "find_openssl", lambda: None)
    with pytest.raises(ProbeError, match="Python 3.15"):
        tls.probe("example.com")


def test_unresolvable_host_gives_a_clear_message() -> None:
    if not tls.python_supports_groups():
        pytest.skip("needs Python 3.15 ssl")
    with pytest.raises(ProbeError, match="could not be resolved"):
        tls.probe("no-such-host.invalid", timeout=3)


network = pytest.mark.skipif(os.environ.get("PQ_NETWORK_TESTS") != "1", reason="set PQ_NETWORK_TESTS=1 to run")


@network
def test_live_probe_of_a_post_quantum_host() -> None:
    result = tls.probe("cloudflare.com")
    assert result.tls_version == "TLSv1.3" and result.post_quantum


def test_python_build_has_group_support() -> None:
    assert hasattr(ssl.SSLContext, "set_groups")


def test_parse_pem_chain_keeps_order() -> None:
    import base64

    blocks = [base64.encodebytes(payload).decode() for payload in (b"leaf-der", b"intermediate-der")]
    output = "".join(
        f"depth={i}\n-----BEGIN CERTIFICATE-----\n{b64}-----END CERTIFICATE-----\n" for i, b64 in enumerate(blocks)
    )
    assert tls.parse_pem_chain(output) == (b"leaf-der", b"intermediate-der")


@network
def test_live_probe_returns_the_chain() -> None:
    result = tls.probe("cloudflare.com")
    assert len(result.chain) >= 2
