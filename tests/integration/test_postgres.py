import os
from datetime import datetime, timezone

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
