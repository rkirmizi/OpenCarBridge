"""Single-device local authentication prototype."""
import hashlib
import hmac
import os

from fastapi import Header, HTTPException


def authenticate_device(
    authorization: str | None = Header(default=None),
) -> str:
    device_id = os.getenv("OCB_DEVICE_ID")
    digest = os.getenv("OCB_DEVICE_TOKEN_SHA256")
    if not device_id or not digest:
        raise HTTPException(status_code=503, detail="Device authentication unavailable")
    if authorization is None or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Invalid device credentials")
    token = authorization.removeprefix("Bearer ")
    candidate = hashlib.sha256(token.encode()).hexdigest()
    if not token or not hmac.compare_digest(candidate, digest):
        raise HTTPException(status_code=401, detail="Invalid device credentials")
    return device_id
