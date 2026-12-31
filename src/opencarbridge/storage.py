"""Persist validated synthetic telemetry in a single transaction."""
from datetime import datetime

from sqlalchemy import Engine, Integer, literal_column, select, text
from sqlalchemy.dialects.postgresql import insert
from sqlmodel import Session

from opencarbridge.database import transaction
from opencarbridge.models import TelemetryReading


def read_history(
    engine: Engine,
    vehicle_id: str,
    metric: str,
    limit: int,
    cursor: tuple[datetime, int] | None,
) -> list[TelemetryReading]:
    statement = select(TelemetryReading).where(
        text("vehicle_id = :vehicle_id AND metric = :metric").bindparams(
            vehicle_id=vehicle_id, metric=metric
        )
    )
    if cursor is not None:
        statement = statement.where(
            text(
                "(observed_at < :cursor_time OR "
                "(observed_at = :cursor_time AND id < :cursor_id))"
            ).bindparams(cursor_time=cursor[0], cursor_id=cursor[1])
        )
    statement = statement.order_by(
        text("observed_at DESC"), text("id DESC")
    ).limit(limit)
    with Session(engine) as session:
        return list(session.execute(statement).scalars().all())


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
