"""Persist validated synthetic telemetry in a single transaction."""
from opencarbridge.database import make_engine, transaction
from opencarbridge.models import TelemetryReading


def store_reading(url: str, reading: TelemetryReading) -> None:
    engine = make_engine(url)
    try:
        with transaction(engine) as session:
            session.add(reading)
    finally:
        engine.dispose()
