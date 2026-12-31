"""Persist versioned reference profiles and validation evidence."""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0003_vehicle_profiles"
down_revision = "0002_telemetry_idempotency"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "reference_variant",
        sa.Column("variant_id", sa.String(), primary_key=True),
        sa.Column("make", sa.String(), nullable=False),
        sa.Column("model", sa.String(), nullable=False),
        sa.Column("year_start", sa.Integer(), nullable=False),
        sa.Column("year_end", sa.Integer(), nullable=False),
        sa.CheckConstraint("variant_id <> ''", name="ck_variant_id_nonempty"),
        sa.CheckConstraint("year_start <= year_end", name="ck_variant_year_range"),
    )
    op.create_table(
        "vehicle_instance",
        sa.Column("vehicle_id", sa.String(), primary_key=True),
        sa.Column(
            "variant_id",
            sa.String(),
            sa.ForeignKey("reference_variant.variant_id"),
            nullable=False,
        ),
        sa.CheckConstraint("vehicle_id <> ''", name="ck_vehicle_instance_id_nonempty"),
    )
    op.create_table(
        "reference_profile_revision",
        sa.Column(
            "id", sa.BigInteger(), sa.Identity(always=True), primary_key=True
        ),
        sa.Column(
            "variant_id",
            sa.String(),
            sa.ForeignKey("reference_variant.variant_id"),
            nullable=False,
        ),
        sa.Column("revision", sa.Integer(), nullable=False),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.Column("attributes", postgresql.JSONB(), nullable=False),
        sa.Column(
            "required_capabilities",
            postgresql.JSONB(),
            server_default=sa.text("'[]'::jsonb"),
            nullable=False,
        ),
        sa.Column("provenance", postgresql.JSONB(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.UniqueConstraint(
            "variant_id", "revision", name="uq_profile_variant_revision"
        ),
        sa.CheckConstraint("revision > 0", name="ck_profile_revision_positive"),
        sa.CheckConstraint("version = 1", name="ck_profile_version"),
        sa.CheckConstraint(
            "jsonb_typeof(attributes) = 'object'",
            name="ck_profile_attributes_object",
        ),
        sa.CheckConstraint(
            "jsonb_typeof(required_capabilities) = 'array'",
            name="ck_profile_required_capabilities_array",
        ),
        sa.CheckConstraint(
            "jsonb_typeof(provenance) = 'object'",
            name="ck_profile_provenance_object",
        ),
    )
    op.create_table(
        "capability_evidence",
        sa.Column(
            "id", sa.BigInteger(), sa.Identity(always=True), primary_key=True
        ),
        sa.Column(
            "profile_revision_id",
            sa.BigInteger(),
            sa.ForeignKey("reference_profile_revision.id"),
            nullable=False,
        ),
        sa.Column("capability", sa.String(), nullable=False),
        sa.Column("status", sa.String(), nullable=False),
        sa.Column("unit", sa.String(), nullable=True),
        sa.Column("freshness_seconds", sa.Integer(), nullable=True),
        sa.Column("evidence", postgresql.JSONB(), nullable=False),
        sa.Column("validated_at", sa.DateTime(timezone=True), nullable=True),
        sa.UniqueConstraint(
            "profile_revision_id",
            "capability",
            name="uq_profile_capability_evidence",
        ),
        sa.CheckConstraint("capability <> ''", name="ck_evidence_capability_nonempty"),
        sa.CheckConstraint(
            "status IN ('validated', 'unvalidated', 'unsupported')",
            name="ck_evidence_status",
        ),
        sa.CheckConstraint(
            "jsonb_typeof(evidence) = 'object'",
            name="ck_evidence_details_object",
        ),
        sa.CheckConstraint(
            "(status = 'validated' AND validated_at IS NOT NULL) "
            "OR (status <> 'validated' AND validated_at IS NULL)",
            name="ck_evidence_validation_timestamp",
        ),
        sa.CheckConstraint(
            "freshness_seconds IS NULL OR freshness_seconds > 0",
            name="ck_evidence_freshness_positive",
        ),
    )
    op.execute(
        """
        CREATE FUNCTION reject_profile_history_mutation() RETURNS trigger AS $$
        BEGIN
            RAISE EXCEPTION 'reference profile history is immutable';
        END;
        $$ LANGUAGE plpgsql
        """
    )
    for table in ("reference_profile_revision", "capability_evidence"):
        op.execute(
            f"""
            CREATE TRIGGER {table}_immutable
            BEFORE UPDATE OR DELETE ON {table}
            FOR EACH ROW EXECUTE FUNCTION reject_profile_history_mutation()
            """
        )


def downgrade() -> None:
    for table in ("capability_evidence", "reference_profile_revision"):
        op.execute(f"DROP TRIGGER {table}_immutable ON {table}")
    op.execute("DROP FUNCTION reject_profile_history_mutation()")
    op.drop_table("capability_evidence")
    op.drop_table("reference_profile_revision")
    op.drop_table("vehicle_instance")
    op.drop_table("reference_variant")
