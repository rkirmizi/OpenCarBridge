import base64
from datetime import datetime, timezone

import pytest
from fastapi import HTTPException

from opencarbridge.pagination import decode_cursor, encode_cursor


def test_cursor_round_trip() -> None:
    observed_at = datetime(2026, 12, 31, 12, 0, tzinfo=timezone.utc)
    cursor = encode_cursor(observed_at, 42)
    assert decode_cursor(cursor) == (observed_at, 42)


@pytest.mark.parametrize(
    "cursor",
    [
        "!",
        "é",
        base64.urlsafe_b64encode(b"no-separator").decode().rstrip("="),
        base64.urlsafe_b64encode(b"2026-01-01T00:00:00\n1").decode().rstrip("="),
        base64.urlsafe_b64encode(b"2026-01-01T00:00:00+00:00\n+1").decode().rstrip("="),
        base64.urlsafe_b64encode(b"2026-01-01T00:00:00+00:00\n0").decode().rstrip("="),
    ],
)
def test_invalid_cursor(cursor: str) -> None:
    with pytest.raises(HTTPException) as invalid:
        decode_cursor(cursor)
    assert invalid.value.status_code == 422
