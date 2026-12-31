import json
import os
from datetime import datetime, timezone
from uuid import uuid4

import pytest
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from opencarbridge.database import make_engine, transaction
from opencarbridge.models import (
    CapabilityEvidence,
    ReferenceProfileRevision,
    ReferenceVariant,
    TelemetryReading,
    VehicleInstance,
)
from opencarbridge.profiles import compare_vehicle_profile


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
    user_token = "integration-user-test-token"
    monkeypatch.setenv(
        "OCB_USER_CREDENTIALS_JSON",
        json.dumps([{
            "user_id": "integration-user",
            "token_sha256": hashlib.sha256(user_token.encode()).hexdigest(),
            "vehicle_ids": ["demo"],
        }]),
    )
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
        history = client.get(
            "/v1/user/vehicles/demo/telemetry?metric=temperature",
            headers={"Authorization": f"Bearer {user_token}"},
        )
    assert response.json() == {"status": "stored", "device_id": "integration-api"}
    assert replay.status_code == 409
    assert replay.json() == {"detail": "Duplicate telemetry request"}
    assert history.status_code == 200
    assert len(history.json()["items"]) == 1
    assert history.json()["items"][0]["vehicle_id"] == "demo"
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


def test_reference_profile_comparison_and_immutable_history() -> None:
    url = os.getenv("OCB_TEST_DATABASE_URL")
    if not url:
        pytest.skip("Requires isolated PostgreSQL integration service")
    engine = make_engine(url)
    variant_id = f"test-{uuid4().hex}"
    vehicle_id = f"test-{uuid4().hex}"
    now = datetime.now(timezone.utc)
    try:
        with transaction(engine) as session:
            session.add(ReferenceVariant(
                variant_id=variant_id,
                make="Test",
                model="Bench",
                year_start=2026,
                year_end=2026,
            ))
            session.flush()
            session.add(VehicleInstance(vehicle_id=vehicle_id, variant_id=variant_id))
            session.flush()
            profile = ReferenceProfileRevision(
                variant_id=variant_id,
                revision=1,
                version=1,
                attributes={"ecu": "A", "firmware": "1"},
                required_capabilities=["coolant_temperature", "fuel_level"],
                provenance={"source": "isolated test"},
                created_at=now,
            )
            session.add(profile)
            session.flush()
            assert profile.id is not None
            session.add(CapabilityEvidence(
                profile_revision_id=profile.id,
                capability="coolant_temperature",
                status="validated",
                evidence={"test": "isolated bench"},
                validated_at=now,
            ))

        report = compare_vehicle_profile(engine, vehicle_id, {"ecu": "A"})
        assert report.comparison.status == "partial"
        assert report.comparison.missing == ("firmware",)
        assert report.revision == 1
        assert report.missing_evidence == ("fuel_level",)
        assert len(report.evidence) == 1

        with pytest.raises(
            SQLAlchemyError, match="reference profile history is immutable"
        ):
            with transaction(engine) as session:
                session.execute(text(
                    "UPDATE reference_profile_revision SET revision = 2 "
                    "WHERE variant_id = :variant_id"
                ), {"variant_id": variant_id})
        with pytest.raises(
            SQLAlchemyError, match="reference profile history is immutable"
        ):
            with transaction(engine) as session:
                session.execute(text(
                    "DELETE FROM capability_evidence WHERE profile_revision_id = "
                    "(SELECT id FROM reference_profile_revision WHERE variant_id = :variant_id)"
                ), {"variant_id": variant_id})
    finally:
        engine.dispose()
