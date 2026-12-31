import hashlib
import json
from datetime import datetime, timezone
from unittest.mock import MagicMock
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import SQLAlchemyError

from opencarbridge.api import app
from opencarbridge.models import TelemetryReading
from opencarbridge.pagination import decode_cursor

client = TestClient(app)


def test_health() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "mode": "synthetic"}


def test_production_requires_https(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("OCB_ENV", "production")
    assert client.get("/health").status_code == 400
    secure_client = TestClient(app, base_url="https://testserver")
    assert secure_client.get("/health").status_code == 200


def test_telemetry() -> None:
    response = client.get("/v1/demo/telemetry")
    assert response.status_code == 200
    readings = response.json()
    assert len(readings) == 1
    reading = readings[0]
    timestamp = datetime.fromisoformat(reading.pop("observed_at"))
    assert timestamp.utcoffset() is not None
    assert reading == {
        "version": 1, "vehicle_id": "demo", "metric": "demo_temperature",
        "value": 21.5, "unit": "C", "source": "synthetic", "quality": "valid",
    }


def _configure_user(monkeypatch: pytest.MonkeyPatch) -> dict[str, str]:
    token = "history-user-token"
    monkeypatch.setenv(
        "OCB_USER_CREDENTIALS_JSON",
        json.dumps([{
            "user_id": "owner",
            "token_sha256": hashlib.sha256(token.encode()).hexdigest(),
            "vehicle_ids": ["demo"],
        }]),
    )
    return {"Authorization": f"Bearer {token}"}


def _reading(reading_id: int | None, observed_at: datetime) -> TelemetryReading:
    return TelemetryReading(
        id=reading_id,
        device_id="bench",
        idempotency_key=uuid4(),
        vehicle_id="demo",
        metric="temperature",
        value=21.5,
        unit="C",
        observed_at=observed_at,
        received_at=observed_at,
        source="synthetic",
        quality="valid",
    )


def test_user_identity_and_vehicle_authorization(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("OCB_USER_CREDENTIALS_JSON", raising=False)
    assert client.get("/v1/user/identity").status_code == 503

    headers = _configure_user(monkeypatch)
    assert client.get("/v1/user/identity").status_code == 401
    identity = client.get("/v1/user/identity", headers=headers)
    assert identity.status_code == 200
    assert identity.json() == {"user_id": "owner"}
    assert client.get(
        "/v1/user/vehicles/other/telemetry?metric=temperature", headers=headers
    ).status_code == 403
    path = "/v1/user/vehicles/demo/telemetry?metric=temperature"
    assert client.get(path, headers=headers).status_code == 503

    engine = MagicMock()
    monkeypatch.setattr(app.state, "engine", engine, raising=False)
    monkeypatch.setattr("opencarbridge.api.read_history", lambda *args: [])
    page = client.get(path, headers=headers)
    assert page.status_code == 200
    assert page.json() == {"items": [], "next_cursor": None}
    assert client.get(
        "/v1/user/vehicles/demo/telemetry?metric=temperature&limit=101",
        headers=headers,
    ).status_code == 422


def test_history_keyset_pages(monkeypatch: pytest.MonkeyPatch) -> None:
    headers = _configure_user(monkeypatch)
    engine = MagicMock()
    monkeypatch.setattr(app.state, "engine", engine, raising=False)
    observed_at = datetime(2026, 12, 31, tzinfo=timezone.utc)
    first = _reading(9, observed_at)
    second = _reading(8, observed_at)
    read = MagicMock(side_effect=[[first, second], [second]])
    monkeypatch.setattr("opencarbridge.api.read_history", read)
    path = "/v1/user/vehicles/demo/telemetry?metric=temperature&limit=1"

    first_page = client.get(path, headers=headers)
    assert first_page.status_code == 200
    payload = first_page.json()
    assert len(payload["items"]) == 1
    assert payload["next_cursor"] is not None
    cursor = decode_cursor(payload["next_cursor"])
    assert cursor == (observed_at, 9)

    next_page = client.get(f"{path}&cursor={payload['next_cursor']}", headers=headers)
    assert next_page.status_code == 200
    assert next_page.json()["next_cursor"] is None
    assert read.call_args_list[1].args == (engine, "demo", "temperature", 2, cursor)


def test_history_storage_failures(monkeypatch: pytest.MonkeyPatch) -> None:
    headers = _configure_user(monkeypatch)
    monkeypatch.setattr(app.state, "engine", MagicMock(), raising=False)
    read = MagicMock(side_effect=SQLAlchemyError("private"))
    monkeypatch.setattr("opencarbridge.api.read_history", read)
    path = "/v1/user/vehicles/demo/telemetry?metric=temperature"
    unavailable = client.get(path, headers=headers)
    assert unavailable.status_code == 503
    assert unavailable.json() == {"detail": "Storage unavailable"}

    read.side_effect = None
    read.return_value = [
        _reading(None, datetime(2026, 12, 31, tzinfo=timezone.utc)),
        _reading(1, datetime(2026, 12, 30, tzinfo=timezone.utc)),
    ]
    invalid_row = client.get(f"{path}&limit=1", headers=headers)
    assert invalid_row.status_code == 503
