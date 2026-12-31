"""Configuration-backed administrator identity for profile review."""
import hashlib
import json
import hmac
import os

from fastapi import Header, HTTPException

def authenticate_admin(
    authorization: str | None = Header(default=None),
) -> str:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Authentication required")
    token = authorization.removeprefix("Bearer ").strip()
    if not token:
        raise HTTPException(status_code=401, detail="Authentication required")
    raw = os.getenv("OCB_ADMIN_CREDENTIALS_JSON")
    if not raw:
        raise HTTPException(status_code=503, detail="Admin identity unavailable")
    try:
        records = json.loads(raw)
    except json.JSONDecodeError:
        raise HTTPException(status_code=503, detail="Admin identity unavailable") from None
    if not isinstance(records, list):
        raise HTTPException(status_code=503, detail="Admin identity unavailable")
    digest = hashlib.sha256(token.encode()).hexdigest()
    for record in records:
        if not isinstance(record, dict):
            continue
        admin_id = record.get("admin_id")
        expected = record.get("token_sha256")
        if (
            isinstance(admin_id, str)
            and isinstance(expected, str)
            and hmac.compare_digest(expected, digest)
        ):
            return admin_id
    raise HTTPException(status_code=401, detail="Invalid credentials")
