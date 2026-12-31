from datetime import datetime, timezone
from unittest.mock import MagicMock

import pytest

from opencarbridge.models import (
    CapabilityEvidence,
    ReferenceProfileRevision,
    VehicleInstance,
)
from opencarbridge.profiles import compare_vehicle_profile


def _session(monkeypatch: pytest.MonkeyPatch, session: MagicMock) -> MagicMock:
    session.__enter__.return_value = session
    monkeypatch.setattr("opencarbridge.profiles.Session", lambda engine: session)
    return session


def test_unknown_vehicle_profile(monkeypatch: pytest.MonkeyPatch) -> None:
    session = _session(monkeypatch, MagicMock())
    session.get.return_value = None

    report = compare_vehicle_profile(MagicMock(), "demo", {"ecu": "A"})

    assert report.comparison.status == "unknown"
    assert report.revision is None
    assert report.provenance == {}
    assert report.evidence == ()
    session.__exit__.assert_called_once()


def test_variant_without_profile_is_unknown(monkeypatch: pytest.MonkeyPatch) -> None:
    session = _session(monkeypatch, MagicMock())
    session.get.return_value = VehicleInstance(vehicle_id="demo", variant_id="pajero")
    session.execute.return_value.scalars.return_value.first.return_value = None

    report = compare_vehicle_profile(MagicMock(), "demo", {"ecu": "A"})

    assert report.comparison.status == "unknown"
    assert report.revision is None
    session.__exit__.assert_called_once()


def test_profile_comparison_reports_provenance_and_evidence(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    observed_at = datetime(2026, 12, 31, tzinfo=timezone.utc)
    profile = ReferenceProfileRevision(
        id=4,
        variant_id="pajero",
        revision=2,
        version=1,
        attributes={"ecu": "A", "firmware": "2"},
        required_capabilities=[
            "coolant_temperature",
            "fuel_level",
            "tire_pressure",
        ],
        provenance={"source": "bench"},
        created_at=observed_at,
    )
    evidence = CapabilityEvidence(
        id=8,
        profile_revision_id=4,
        capability="coolant_temperature",
        status="unvalidated",
        evidence={"reason": "not tested"},
        validated_at=None,
    )
    unsupported = CapabilityEvidence(
        id=9,
        profile_revision_id=4,
        capability="tire_pressure",
        status="unsupported",
        evidence={"reason": "not present on this variant"},
        validated_at=None,
    )
    session = _session(monkeypatch, MagicMock())
    session.get.return_value = VehicleInstance(vehicle_id="demo", variant_id="pajero")
    profile_result = MagicMock()
    profile_result.scalars.return_value.first.return_value = profile
    evidence_result = MagicMock()
    evidence_result.scalars.return_value.all.return_value = [evidence, unsupported]
    session.execute.side_effect = [profile_result, evidence_result]

    report = compare_vehicle_profile(MagicMock(), "demo", {"ecu": "B", "extra": "x"})

    assert report.comparison.status == "partial"
    assert report.comparison.missing == ("firmware",)
    assert report.comparison.different == ("ecu",)
    assert report.comparison.extra == ("extra",)
    assert report.revision == 2
    assert report.provenance == {"source": "bench"}
    assert report.missing_evidence == ("coolant_temperature", "fuel_level")
    assert report.evidence == (evidence, unsupported)
    session.__exit__.assert_called_once()
