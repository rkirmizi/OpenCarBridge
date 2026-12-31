"""Opaque keyset cursors for telemetry history."""
import binascii
from base64 import b64decode, urlsafe_b64encode
from datetime import datetime

from fastapi import HTTPException


def encode_cursor(observed_at: datetime, reading_id: int) -> str:
    payload = f"{observed_at.isoformat()}\n{reading_id}".encode()
    return urlsafe_b64encode(payload).decode().rstrip("=")


def decode_cursor(cursor: str) -> tuple[datetime, int]:
    try:
        encoded = cursor.encode("ascii")
        padded = encoded + b"=" * (-len(encoded) % 4)
        decoded = b64decode(padded, altchars=b"-_", validate=True).decode()
        observed_at_text, reading_id_text = decoded.split("\n", maxsplit=1)
        observed_at = datetime.fromisoformat(observed_at_text)
        reading_id = int(reading_id_text)
        if (
            observed_at.utcoffset() is None
            or str(reading_id) != reading_id_text
            or reading_id < 1
        ):
            raise ValueError("Invalid cursor values")
    except (binascii.Error, UnicodeError, ValueError):
        raise HTTPException(status_code=422, detail="Invalid telemetry cursor") from None
    return observed_at, reading_id
