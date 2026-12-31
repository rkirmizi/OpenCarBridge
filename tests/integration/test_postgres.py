import os
from datetime import datetime, timezone
from uuid import uuid4

import pytest
from sqlalchemy import text

from opencarbridge.database import make_engine, transaction
from opencarbridge.models import TelemetryReading


def test_postgres_round_trip() -> None:
    url = os.getenv("OCB_TEST_DATABASE_URL")
    if not url:
        pytest.skip("Requires isolated PostgreSQL integration service")
    engine = make_engine(url)
    try:
        now = datetime.now(timezone.utc)
        with transaction(engine) as session:
            reading = TelemetryReading(
                device_id="bench", vehicle_id="demo", metric="temperature",
                idempotency_key=uuid4(),
                value=None, unit=None, observed_at=now, received_at=now,
                source="synthetic", quality="unavailable",
            )
            session.add(reading)
            session.flush()
            assert reading.id is not None
            result: object = session.execute(
                text("SELECT jsonb_typeof(value) FROM telemetry_reading WHERE id = :id"),
                {"id": reading.id},
            ).scalar_one()
            assert result == "null"
            session.delete(reading)
    finally:
        engine.dispose()


def test_api_persistence(monkeypatch: pytest.MonkeyPatch) -> None:
    import hashlib

    from fastapi.testclient import TestClient

    from opencarbridge.api import app

    url = os.getenv("OCB_TEST_DATABASE_URL")
    if not url:
        pytest.skip("Requires isolated PostgreSQL integration service")
    monkeypatch.setenv("OCB_DATABASE_URL", url)
    monkeypatch.setenv("OCB_DEVICE_ID", "integration-api")
    monkeypatch.setenv("OCB_DEVICE_TOKEN_SHA256", hashlib.sha256(b"test").hexdigest())
    monkeypatch.setenv("OCB_DEVICE_VEHICLE_ID", "demo")
    headers = {
        "Authorization": "Bearer test",
        "Idempotency-Key": str(uuid4()),
    }
    payload = {
        "version": 1, "vehicle_id": "demo", "metric": "temperature",
        "value": None, "unit": None, "observed_at": "2026-01-01T00:00:00Z",
        "source": "synthetic", "quality": "unavailable",
    }
    with TestClient(app) as client:
        response = client.post(
            "/v1/device/telemetry",
            headers=headers,
            json=payload,
        )
        replay = client.post("/v1/device/telemetry", headers=headers, json=payload)
    assert response.json() == {"status": "stored", "device_id": "integration-api"}
    assert replay.status_code == 409
    assert replay.json() == {"detail": "Duplicate telemetry request"}
    engine = make_engine(url)
    try:
        with transaction(engine) as session:
            result: object = session.execute(text(
                "SELECT count(*) FROM telemetry_reading WHERE device_id = 'integration-api'"
            )).scalar_one()
            assert result == 1
            session.execute(text(
                "DELETE FROM telemetry_reading WHERE device_id = 'integration-api'"
            ))
    finally:
        engine.dispose()
