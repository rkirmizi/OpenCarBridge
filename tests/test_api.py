from datetime import datetime

from fastapi.testclient import TestClient

from opencarbridge.api import app

client = TestClient(app)


def test_health() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "mode": "synthetic"}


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
