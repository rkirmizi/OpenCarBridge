import hashlib
from uuid import uuid4

import pytest
from sqlalchemy.exc import SQLAlchemyError
from unittest.mock import MagicMock
from fastapi.testclient import TestClient

from opencarbridge.api import app


def test_ingestion(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("OCB_DEVICE_ID", "bench")
    monkeypatch.setenv("OCB_DEVICE_TOKEN_SHA256", hashlib.sha256(b"test").hexdigest())
    monkeypatch.delenv("OCB_DEVICE_VEHICLE_ID", raising=False)
    client = TestClient(app)
    path = "/v1/device/telemetry"
    headers = {
        "Authorization": "Bearer test",
        "Idempotency-Key": "c0a80123-4567-489a-bcde-0123456789ab",
    }
    data = {
        "version": 1, "vehicle_id": "demo", "metric": "temperature",
        "value": 21.5, "unit": "C", "observed_at": "2026-01-01T00:00:00Z",
        "source": "synthetic", "quality": "valid",
    }
    assert client.post(path, json=data).status_code == 401
    assert client.post(path, json=data, headers=headers).status_code == 403
    monkeypatch.setenv("OCB_DEVICE_VEHICLE_ID", "demo")
    monkeypatch.delenv("OCB_DATABASE_URL", raising=False)
    assert client.post(path, json=data, headers=headers).status_code == 503
    monkeypatch.setattr(app.state, "engine", MagicMock(), raising=False)
    store = MagicMock(side_effect=SQLAlchemyError("private"))
    monkeypatch.setattr("opencarbridge.api.store_reading", store)
    response = client.post(path, json=data, headers=headers)
    assert response.status_code == 503
    assert response.json() == {"detail": "Storage unavailable"}
    store.side_effect = None
    store.return_value = True
    assert client.post(path, json=data, headers=headers).json() == {
        "status": "stored", "device_id": "bench",
    }
    store.return_value = False
    assert client.post(path, json=data, headers=headers).status_code == 409
    assert client.post(
        path, json=data, headers={"Authorization": "Bearer test"}
    ).status_code == 422
    assert client.post(
        path, json=data, headers={**headers, "Idempotency-Key": "invalid"}
    ).status_code == 422
    assert client.post(
        path, json={**data, "vehicle_id": "other"}, headers=headers
    ).status_code == 403
    assert client.post(
        path, json={**data, "observed_at": "invalid"}, headers=headers
    ).status_code == 422
    store.return_value = True
    for quality, value, status in (
        ("valid", 0, 200),
        ("valid", False, 200),
        ("valid", "demo", 200),
        ("valid", None, 422),
        ("unavailable", None, 200),
        ("unavailable", 0, 422),
        ("invalid", None, 200),
        ("invalid", 12.6, 422),
    ):
        assert client.post(
            path, json={**data, "quality": quality, "value": value},
            headers={**headers, "Idempotency-Key": str(uuid4())},
        ).status_code == status
