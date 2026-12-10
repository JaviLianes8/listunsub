"""Seeded offline properties; every address and list identifier is synthetic."""

from __future__ import annotations

import random
import string
from urllib.parse import parse_qs, urlsplit

from listunsub import ListUnsubscribeError, build, build_mailto, parse, parse_header, parse_mailto


def test_order_and_duplicates_survive_rendering() -> None:
    rng = random.Random(2369)
    for _ in range(600):
        links = [f"https://example.test/{rng.randrange(6)}" for _ in range(rng.randrange(1, 24))]
        assert parse(build(links), strict=True) == links


def test_mailto_query_matches_standard_library() -> None:
    rng = random.Random(6068)
    alphabet = "ñ%?&=+/ é" + string.ascii_letters
    for _ in range(400):
        subject = "".join(rng.choices(alphabet, k=rng.randrange(1, 45)))
        uri = build_mailto("fixture@example.test", subject=subject)
        assert parse_qs(urlsplit(uri).query)["subject"] == [subject]
        assert parse_mailto(uri, strict=True).subject == subject


def test_mixed_field_text_is_deterministic() -> None:
    rng = random.Random(8058)
    for _ in range(1200):
        text = "".join(rng.choices("()<> ,:/abc?=;_%", k=rng.randrange(0, 100)))
        for strict in (False, True):
            try:
                result = parse_header(text, strict=strict)
            except ListUnsubscribeError as error:
                assert error.reason
            else:
                assert tuple(parse(text, strict=strict)) == result.uris
