from datetime import datetime, timezone
from unittest.mock import MagicMock

import pytest

from opencarbridge.alerts import ThresholdPolicy
from opencarbridge.models import ThresholdPolicyRecord
from opencarbridge.threshold_storage import (
    evaluate_threshold_record,
    list_thresholds,
    put_threshold,
)


def _session(monkeypatch: pytest.MonkeyPatch, session: MagicMock) -> MagicMock:
    session.__enter__.return_value = session
    monkeypatch.setattr(
        "opencarbridge.threshold_storage.Session", lambda engine: session
    )
    return session


def test_list_and_put_threshold(monkeypatch: pytest.MonkeyPatch) -> None:
    session = _session(monkeypatch, MagicMock())
    session.execute.return_value.scalars.return_value.all.return_value = []
    assert list_thresholds(MagicMock(), "owner", "demo") == ()

    session.execute.return_value.scalars.return_value.first.return_value = None
    policy = ThresholdPolicy("high_temperature", upper=100, hysteresis=5)
    row = put_threshold(MagicMock(), "owner", "demo", "temperature", policy)
    assert row.code == "high_temperature"
    assert row.vehicle_id == "demo"


def test_put_updates_existing_and_evaluates(monkeypatch: pytest.MonkeyPatch) -> None:
    session = _session(monkeypatch, MagicMock())
    existing = ThresholdPolicyRecord(
        id=1,
        user_id="owner",
        vehicle_id="demo",
        metric="temperature",
        code="high_temperature",
        upper=100,
        hysteresis=5,
        active=False,
        updated_at=datetime(2026, 12, 31, tzinfo=timezone.utc),
    )
    existing.active = False
    session.execute.return_value.scalars.return_value.first.return_value = existing
    policy = ThresholdPolicy("high_temperature", upper=90, hysteresis=3)
    row = put_threshold(MagicMock(), "owner", "demo", "temperature", policy)
    assert row.upper == 90

    active, transitioned, event = evaluate_threshold_record(
        MagicMock(),
        "owner",
        "demo",
        "temperature",
        "high_temperature",
        91,
        datetime(2026, 12, 31, tzinfo=timezone.utc),
    )
    assert active is True
    assert transitioned is True
    assert event is not None

    session.execute.return_value.scalars.return_value.first.return_value = None
    missing = evaluate_threshold_record(
        MagicMock(),
        "owner",
        "demo",
        "temperature",
        "missing",
        50,
        datetime(2026, 12, 31, tzinfo=timezone.utc),
    )
    assert missing == (False, False, None)

    existing.active = False
    session.execute.return_value.scalars.return_value.first.return_value = existing
    stable = evaluate_threshold_record(
        MagicMock(),
        "owner",
        "demo",
        "temperature",
        "high_temperature",
        50,
        datetime(2026, 12, 31, tzinfo=timezone.utc),
    )
    assert stable[1] is False
