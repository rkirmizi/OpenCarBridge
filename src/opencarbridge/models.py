"""Persistence models; API validation remains separate."""
from datetime import datetime
from uuid import UUID

from sqlalchemy import (
    BigInteger,
    Column,
    DateTime,
    ForeignKey,
    Identity,
    Integer,
    String,
    UniqueConstraint,
    Uuid,
)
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


class ReferenceVariant(SQLModel, table=True):
    __tablename__ = "reference_variant"

    variant_id: str = Field(primary_key=True, min_length=1)
    make: str
    model: str
    year_start: int
    year_end: int


class VehicleInstance(SQLModel, table=True):
    __tablename__ = "vehicle_instance"

    vehicle_id: str = Field(primary_key=True, min_length=1)
    variant_id: str = Field(
        sa_column=Column(
            String, ForeignKey("reference_variant.variant_id"), nullable=False
        )
    )


class ReferenceProfileRevision(SQLModel, table=True):
    __tablename__ = "reference_profile_revision"
    __table_args__ = (
        UniqueConstraint("variant_id", "revision", name="uq_profile_variant_revision"),
    )

    id: int | None = Field(
        default=None,
        sa_column=Column(BigInteger, Identity(always=True), primary_key=True),
    )
    variant_id: str = Field(
        sa_column=Column(
            String, ForeignKey("reference_variant.variant_id"), nullable=False
        )
    )
    revision: int = Field(sa_column=Column(Integer, nullable=False))
    version: int = Field(default=1, sa_column=Column(Integer, nullable=False))
    attributes: dict[str, str] = Field(sa_column=Column(JSONB, nullable=False))
    required_capabilities: list[str] = Field(
        sa_column=Column(JSONB, nullable=False)
    )
    provenance: dict[str, str] = Field(sa_column=Column(JSONB, nullable=False))
    created_at: datetime = Field(
        sa_column=Column(DateTime(timezone=True), nullable=False)
    )


class CapabilityEvidence(SQLModel, table=True):
    __tablename__ = "capability_evidence"
    __table_args__ = (
        UniqueConstraint(
            "profile_revision_id", "capability", name="uq_profile_capability_evidence"
        ),
    )

    id: int | None = Field(
        default=None,
        sa_column=Column(BigInteger, Identity(always=True), primary_key=True),
    )
    profile_revision_id: int = Field(
        sa_column=Column(
            BigInteger,
            ForeignKey("reference_profile_revision.id"),
            nullable=False,
        )
    )
    capability: str
    status: str
    unit: str | None = None
    freshness_seconds: int | None = None
    evidence: dict[str, str] = Field(sa_column=Column(JSONB, nullable=False))
    validated_at: datetime | None = Field(
        default=None, sa_column=Column(DateTime(timezone=True), nullable=True)
    )


class ThresholdPolicyRecord(SQLModel, table=True):
    __tablename__ = "threshold_policy"
    __table_args__ = (
        UniqueConstraint(
            "user_id", "vehicle_id", "metric", "code",
            name="uq_threshold_policy_owner_vehicle_metric_code",
        ),
    )

    id: int | None = Field(
        default=None,
        sa_column=Column(BigInteger, Identity(always=True), primary_key=True),
    )
    user_id: str
    vehicle_id: str
    metric: str
    code: str
    lower: float | None = None
    upper: float | None = None
    hysteresis: float = Field(default=0.0)
    active: bool = Field(default=False)
    updated_at: datetime = Field(
        sa_column=Column(DateTime(timezone=True), nullable=False)
    )


class ProfileSubmission(SQLModel, table=True):
    __tablename__ = "profile_submission"

    id: int | None = Field(
        default=None,
        sa_column=Column(BigInteger, Identity(always=True), primary_key=True),
    )
    variant_id: str
    revision: int
    attributes: dict[str, str] = Field(sa_column=Column(JSONB, nullable=False))
    required_capabilities: list[str] = Field(
        sa_column=Column(JSONB, nullable=False)
    )
    provenance: dict[str, str] = Field(sa_column=Column(JSONB, nullable=False))
    status: str = Field(default="submitted")
    submitted_by: str
    submitted_at: datetime = Field(
        sa_column=Column(DateTime(timezone=True), nullable=False)
    )
    reviewed_by: str | None = None
    reviewed_at: datetime | None = Field(
        sa_column=Column(DateTime(timezone=True), nullable=True)
    )
