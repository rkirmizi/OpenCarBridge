"""Persist validated synthetic telemetry in a single transaction."""
from sqlalchemy import Engine

from opencarbridge.database import transaction
from opencarbridge.models import TelemetryReading


def store_reading(engine: Engine, reading: TelemetryReading) -> None:
    with transaction(engine) as session:
        session.add(reading)
