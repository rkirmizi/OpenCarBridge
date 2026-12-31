"""Persist threshold policies and profile submission review state."""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0004_thresholds_profiles"
down_revision = "0003_vehicle_profiles"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "threshold_policy",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=True), primary_key=True),
        sa.Column("user_id", sa.String(), nullable=False),
        sa.Column("vehicle_id", sa.String(), nullable=False),
        sa.Column("metric", sa.String(), nullable=False),
        sa.Column("code", sa.String(), nullable=False),
        sa.Column("lower", sa.Float(), nullable=True),
        sa.Column("upper", sa.Float(), nullable=True),
        sa.Column("hysteresis", sa.Float(), server_default="0", nullable=False),
        sa.Column("active", sa.Boolean(), server_default=sa.text("false"), nullable=False),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.UniqueConstraint(
            "user_id",
            "vehicle_id",
            "metric",
            "code",
            name="uq_threshold_policy_owner_vehicle_metric_code",
        ),
        sa.CheckConstraint("metric <> ''", name="ck_threshold_metric_nonempty"),
        sa.CheckConstraint("code <> ''", name="ck_threshold_code_nonempty"),
        sa.CheckConstraint("hysteresis >= 0", name="ck_threshold_hysteresis_positive"),
    )
    op.create_table(
        "profile_submission",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=True), primary_key=True),
        sa.Column("variant_id", sa.String(), nullable=False),
        sa.Column("revision", sa.Integer(), nullable=False),
        sa.Column("attributes", postgresql.JSONB(), nullable=False),
        sa.Column("required_capabilities", postgresql.JSONB(), nullable=False),
        sa.Column("provenance", postgresql.JSONB(), nullable=False),
        sa.Column(
            "status",
            sa.String(),
            server_default="submitted",
            nullable=False,
        ),
        sa.Column("submitted_by", sa.String(), nullable=False),
        sa.Column(
            "submitted_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("reviewed_by", sa.String(), nullable=True),
        sa.Column("reviewed_at", sa.DateTime(timezone=True), nullable=True),
        sa.UniqueConstraint(
            "variant_id", "revision", name="uq_profile_submission_variant_revision"
        ),
        sa.CheckConstraint("revision > 0", name="ck_submission_revision_positive"),
        sa.CheckConstraint(
            "status IN ('submitted', 'approved', 'rejected')",
            name="ck_submission_status",
        ),
        sa.CheckConstraint(
            "jsonb_typeof(attributes) = 'object'",
            name="ck_submission_attributes_object",
        ),
        sa.CheckConstraint(
            "jsonb_typeof(required_capabilities) = 'array'",
            name="ck_submission_capabilities_array",
        ),
        sa.CheckConstraint(
            "jsonb_typeof(provenance) = 'object'",
            name="ck_submission_provenance_object",
        ),
    )


def downgrade() -> None:
    op.drop_table("profile_submission")
    op.drop_table("threshold_policy")
