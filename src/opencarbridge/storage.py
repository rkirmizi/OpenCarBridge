"""Persist validated synthetic telemetry in a single transaction."""
from sqlalchemy import Engine, Integer, literal_column
from sqlalchemy.dialects.postgresql import insert

from opencarbridge.database import transaction
from opencarbridge.models import TelemetryReading


def store_reading(engine: Engine, reading: TelemetryReading) -> bool:
    statement = (
        insert(TelemetryReading)
        .values(reading.model_dump(exclude={"id"}))
        .on_conflict_do_nothing(constraint="uq_telemetry_device_idempotency_key")
        .returning(literal_column("1", type_=Integer))
    )
    with transaction(engine) as session:
        inserted_marker = session.execute(statement).scalar_one_or_none()
    return inserted_marker is not None
