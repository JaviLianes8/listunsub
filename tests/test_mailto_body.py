"""Contract for line breaks in the mailto body, RFC 6068 section 5."""

from __future__ import annotations

import pytest

from listunsub import ListUnsubscribeError, build_mailto, parse_mailto


@pytest.mark.parametrize("separator", ["\n", "\r", "\r\n"])
def test_body_argument_and_fields_encode_line_breaks_uniformly(separator: str) -> None:
    address = "fixture@example.test"
    value = f"line one{separator}line two"
    expected = "line%20one%0D%0Aline%20two"
    for name in ("body", "BODY", "BoDy"):
        uri = build_mailto(address, fields=[(name, value)])
        assert uri == f"mailto:{address}?{name}={expected}"
        assert parse_mailto(uri, strict=True).body == "line one\r\nline two"
    assert build_mailto(address, body=value) == f"mailto:{address}?body={expected}"


def test_duplicate_body_fields_are_still_rejected() -> None:
    with pytest.raises(ListUnsubscribeError, match="repeated"):
        build_mailto("fixture@example.test", fields=[("BODY", "line one"), ("body", "line two")])
    with pytest.raises(ListUnsubscribeError, match="repeated"):
        build_mailto("fixture@example.test", body="line one", fields=[("BODY", "line two")])
