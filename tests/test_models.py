from datetime import datetime, timezone

from opencarbridge.models import TelemetryReading


def test_telemetry_model() -> None:
    now = datetime.now(timezone.utc)
    reading = TelemetryReading(
        device_id="bench", vehicle_id="demo", metric="temperature",
        value=None, unit=None, observed_at=now, received_at=now,
        source="synthetic", quality="unavailable",
    )
    assert reading.id is None
    assert reading.value is None
    assert reading.version == 1
    assert reading.vehicle_id == "demo"
