"""Read-only comparison against immutable technical reference profiles."""
from dataclasses import dataclass

from sqlalchemy import Engine, select, text
from sqlmodel import Session

from opencarbridge.compatibility import Comparison, compare
from opencarbridge.models import (
    CapabilityEvidence,
    ReferenceProfileRevision,
    VehicleInstance,
)


@dataclass(frozen=True)
class ProfileReport:
    comparison: Comparison
    revision: int | None
    provenance: dict[str, str]
    missing_evidence: tuple[str, ...]
    evidence: tuple[CapabilityEvidence, ...]


def compare_vehicle_profile(
    engine: Engine, vehicle_id: str, observed: dict[str, str]
) -> ProfileReport:
    with Session(engine) as session:
        instance = session.get(VehicleInstance, vehicle_id)
        if instance is None:
            return ProfileReport(compare(observed, None), None, {}, (), ())
        profile = session.execute(
            select(ReferenceProfileRevision)
            .where(
                text("variant_id = :variant_id").bindparams(
                    variant_id=instance.variant_id
                )
            )
            .order_by(text("revision DESC"))
            .limit(1)
        ).scalars().first()
        if profile is None:
            return ProfileReport(compare(observed, None), None, {}, (), ())
        evidence = tuple(
            session.execute(
                select(CapabilityEvidence)
                .where(
                    text("profile_revision_id = :profile_revision_id").bindparams(
                        profile_revision_id=profile.id
                    )
                )
                .order_by(text("capability"))
            ).scalars().all()
        )
    return ProfileReport(
        comparison=compare(observed, profile.attributes),
        revision=profile.revision,
        provenance=profile.provenance,
        missing_evidence=tuple(sorted(
            set(profile.required_capabilities)
            - {
                item.capability
                for item in evidence
                if item.status in {"validated", "unsupported"}
            }
        )),
        evidence=evidence,
    )
