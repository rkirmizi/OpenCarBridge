"""Authenticated profile submission and review workflow."""
from datetime import datetime, timezone

from sqlalchemy import Engine, select, text
from sqlmodel import Session

from opencarbridge.models import ProfileSubmission


def submit_profile(
    engine: Engine,
    variant_id: str,
    revision: int,
    attributes: dict[str, str],
    required_capabilities: list[str],
    provenance: dict[str, str],
    submitted_by: str,
) -> ProfileSubmission:
    with Session(engine) as session:
        with session.begin():
            existing = session.execute(
                select(ProfileSubmission).where(text(
                    "variant_id = :variant_id AND revision = :revision"
                ).bindparams(variant_id=variant_id, revision=revision))
            ).scalars().first()
            if existing is not None:
                raise ValueError("Profile submission already exists")
            row = ProfileSubmission(
                variant_id=variant_id,
                revision=revision,
                attributes=attributes,
                required_capabilities=required_capabilities,
                provenance=provenance,
                status="submitted",
                submitted_by=submitted_by,
                submitted_at=datetime.now(timezone.utc),
                reviewed_by=None,
                reviewed_at=None,
            )
            session.add(row)
            session.flush()
            session.expunge(row)
            return row


def review_profile(
    engine: Engine,
    submission_id: int,
    status: str,
    reviewed_by: str,
) -> ProfileSubmission | None:
    if status not in {"approved", "rejected"}:
        raise ValueError("Invalid profile review status")
    with Session(engine) as session:
        with session.begin():
            row = session.get(ProfileSubmission, submission_id)
            if row is None:
                return None
            if row.status != "submitted":
                raise ValueError("Profile submission was already reviewed")
            row.status = status
            row.reviewed_by = reviewed_by
            row.reviewed_at = datetime.now(timezone.utc)
            session.flush()
            session.expunge(row)
            return row
