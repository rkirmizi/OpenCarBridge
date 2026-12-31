"""Persistence models; API validation remains separate."""
from datetime import datetime
from uuid import UUID

from sqlalchemy import BigInteger, Column, DateTime, Identity, UniqueConstraint, Uuid
from sqlalchemy.dialects.postgresql import JSONB
from sqlmodel import Field, SQLModel


class TelemetryReading(SQLModel, table=True):
    __tablename__ = "telemetry_reading"
    __table_args__ = (
        UniqueConstraint(
            "device_id", "idempotency_key", name="uq_telemetry_device_idempotency_key"
        ),
    )

    id: int | None = Field(
        default=None, sa_column=Column(BigInteger, Identity(always=True), primary_key=True)
    )
    device_id: str
    idempotency_key: UUID = Field(sa_column=Column(Uuid(as_uuid=True), nullable=False))
    vehicle_id: str
    metric: str
    version: int = 1
    value: float | bool | str | None = Field(sa_column=Column(JSONB, nullable=False))
    unit: str | None
    observed_at: datetime = Field(sa_column=Column(DateTime(timezone=True), nullable=False))
    received_at: datetime = Field(sa_column=Column(DateTime(timezone=True), nullable=False))
    source: str
    quality: str
