"""Diagnostic strings must not copy opaque user input."""

from __future__ import annotations

import pytest

from listunsub import ListUnsubscribeError, build, parse_mailto, signed_headers


@pytest.mark.parametrize("size", [32, 8192])
def test_diagnostics_do_not_repeat_input(size: int) -> None:
    marker = "private-token-" + "x" * size
    for func, value in (
        (parse_mailto, "https://example.test/" + marker),
        (signed_headers, marker),
    ):
        with pytest.raises(ListUnsubscribeError) as caught:
            func(value)
        assert marker not in str(caught.value)
        assert len(caught.value.reason) < 160
    with pytest.raises(ListUnsubscribeError) as caught:
        build([marker])
    assert marker not in caught.value.reason
