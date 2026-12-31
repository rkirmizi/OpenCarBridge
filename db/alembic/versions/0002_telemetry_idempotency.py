"""Add per-device telemetry idempotency keys."""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0002_telemetry_idempotency"
down_revision = "0001_telemetry"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "telemetry_reading",
        sa.Column("idempotency_key", postgresql.UUID(as_uuid=True), nullable=True),
    )
    op.execute(
        "UPDATE telemetry_reading SET idempotency_key = gen_random_uuid() "
        "WHERE idempotency_key IS NULL"
    )
    op.alter_column("telemetry_reading", "idempotency_key", nullable=False)
    op.create_unique_constraint(
        "uq_telemetry_device_idempotency_key",
        "telemetry_reading",
        ["device_id", "idempotency_key"],
    )


def downgrade() -> None:
    op.drop_constraint(
        "uq_telemetry_device_idempotency_key", "telemetry_reading", type_="unique"
    )
    op.drop_column("telemetry_reading", "idempotency_key")
