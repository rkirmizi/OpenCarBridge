import hashlib
import json

import pytest
from fastapi import HTTPException

from opencarbridge.user_identity import authenticate_user


def _credential(
    user_id: str = "owner",
    token: str = "owner-token",
    vehicle_ids: list[str] | None = None,
) -> dict[str, object]:
    return {
        "user_id": user_id,
        "token_sha256": hashlib.sha256(token.encode()).hexdigest(),
        "vehicle_ids": ["demo"] if vehicle_ids is None else vehicle_ids,
    }


def test_user_authentication_fail_closed(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("OCB_USER_CREDENTIALS_JSON", raising=False)
    with pytest.raises(HTTPException) as unavailable:
        authenticate_user("Bearer owner-token")
    assert unavailable.value.status_code == 503

    invalid_credentials = (
        "not-json",
        "[]",
        json.dumps([_credential(vehicle_ids=[])]),
        json.dumps([_credential(user_id=" ")]),
        json.dumps([_credential(vehicle_ids=["demo", "demo"])]),
        json.dumps([_credential(vehicle_ids=[" "])]),
    )
    for configured in invalid_credentials:
        monkeypatch.setenv("OCB_USER_CREDENTIALS_JSON", configured)
        with pytest.raises(HTTPException) as unavailable:
            authenticate_user("Bearer owner-token")
        assert unavailable.value.status_code == 503


@pytest.mark.parametrize(
    "credentials",
    [
        [_credential(), _credential(user_id="owner", token="other-token")],
        [_credential(), _credential(user_id="other", token="owner-token")],
    ],
)
def test_duplicate_user_configuration_is_unavailable(
    monkeypatch: pytest.MonkeyPatch, credentials: list[dict[str, object]]
) -> None:
    monkeypatch.setenv("OCB_USER_CREDENTIALS_JSON", json.dumps(credentials))
    with pytest.raises(HTTPException) as unavailable:
        authenticate_user("Bearer owner-token")
    assert unavailable.value.status_code == 503


def test_user_authentication(monkeypatch: pytest.MonkeyPatch) -> None:
    users = [
        _credential("owner", "owner-token", ["demo", "fleet-2"]),
        _credential("reader", "reader-token", ["fleet-3"]),
    ]
    monkeypatch.setenv("OCB_USER_CREDENTIALS_JSON", json.dumps(users))

    for authorization in (None, "Basic owner-token", "Bearer wrong", "Bearer "):
        with pytest.raises(HTTPException) as invalid:
            authenticate_user(authorization)
        assert invalid.value.status_code == 401

    identity = authenticate_user("Bearer owner-token")
    assert identity.user_id == "owner"
    assert identity.vehicle_ids == frozenset({"demo", "fleet-2"})
