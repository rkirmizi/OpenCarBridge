"""Initial telemetry schema."""

from alembic import op

revision = "0001_telemetry"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("""CREATE TABLE telemetry_reading (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    device_id text NOT NULL CHECK (device_id <> ''),
    vehicle_id text NOT NULL CHECK (vehicle_id <> ''),
    metric text NOT NULL CHECK (metric <> ''),
    version integer NOT NULL CHECK (version = 1),
    value jsonb NOT NULL,
    unit text,
    observed_at timestamptz NOT NULL,
    received_at timestamptz NOT NULL DEFAULT now(),
    source text NOT NULL CHECK (source IN ('synthetic', 'oem', 'accessory')),
    quality text NOT NULL CHECK (quality IN ('valid', 'unavailable', 'invalid')),
    CHECK (
        (quality = 'valid' AND jsonb_typeof(value) IN ('number', 'boolean', 'string'))
        OR (quality IN ('unavailable', 'invalid') AND value = 'null'::jsonb)
    )
)""")
    op.execute("""CREATE INDEX telemetry_vehicle_metric_time_idx
    ON telemetry_reading (vehicle_id, metric, observed_at DESC, id DESC)""")


def downgrade() -> None:
    op.drop_table("telemetry_reading")
