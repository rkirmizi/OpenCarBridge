import hashlib
import json

import pytest
from fastapi import HTTPException

from opencarbridge.admin_identity import authenticate_admin


def test_admin_identity_fail_closed(monkeypatch: pytest.MonkeyPatch) -> None:
    for authorization in (None, "Basic abc", "Bearer ", ""):
        with pytest.raises(HTTPException) as error:
            authenticate_admin(authorization)
        assert error.value.status_code == 401

    monkeypatch.delenv("OCB_ADMIN_CREDENTIALS_JSON", raising=False)
    with pytest.raises(HTTPException) as error:
        authenticate_admin("Bearer secret")
    assert error.value.status_code == 503

    for raw in ("invalid", "{}", "null"):
        monkeypatch.setenv("OCB_ADMIN_CREDENTIALS_JSON", raw)
        with pytest.raises(HTTPException) as error:
            authenticate_admin("Bearer secret")
        assert error.value.status_code == 503


def test_admin_identity_accepts_single_unique_token(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    token = "profile-admin"
    monkeypatch.setenv(
        "OCB_ADMIN_CREDENTIALS_JSON",
        json.dumps([
            {"admin_id": "reviewer", "token_sha256": hashlib.sha256(token.encode()).hexdigest()},
            {"ignored": True},
            "not-a-record",
        ]),
    )
    assert authenticate_admin(f"Bearer {token}") == "reviewer"
    with pytest.raises(HTTPException) as error:
        authenticate_admin("Bearer wrong")
    assert error.value.status_code == 401
