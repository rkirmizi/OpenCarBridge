import hashlib
import json
from datetime import datetime, timezone
from unittest.mock import MagicMock
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import SQLAlchemyError

from opencarbridge.api import app
from opencarbridge.compatibility import Comparison
from opencarbridge.models import CapabilityEvidence, TelemetryReading
from opencarbridge.pagination import decode_cursor
from opencarbridge.profiles import ProfileReport

client = TestClient(app)


def test_health() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "mode": "synthetic"}


def test_production_requires_https(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("OCB_ENV", "production")
    assert client.get("/health").status_code == 400
    secure_client = TestClient(app, base_url="https://testserver")
    assert secure_client.get("/health").status_code == 200


def test_telemetry() -> None:
    response = client.get("/v1/demo/telemetry")
    assert response.status_code == 200
    readings = response.json()
    assert len(readings) == 1
    reading = readings[0]
    timestamp = datetime.fromisoformat(reading.pop("observed_at"))
    assert timestamp.utcoffset() is not None
    assert reading == {
        "version": 1, "vehicle_id": "demo", "metric": "demo_temperature",
        "value": 21.5, "unit": "C", "source": "synthetic", "quality": "valid",
    }


def _configure_user(monkeypatch: pytest.MonkeyPatch) -> dict[str, str]:
    token = "history-user-token"
    monkeypatch.setenv(
        "OCB_USER_CREDENTIALS_JSON",
        json.dumps([{
            "user_id": "owner",
            "token_sha256": hashlib.sha256(token.encode()).hexdigest(),
            "vehicle_ids": ["demo"],
        }]),
    )
    return {"Authorization": f"Bearer {token}"}


def _reading(reading_id: int | None, observed_at: datetime) -> TelemetryReading:
    return TelemetryReading(
        id=reading_id,
        device_id="bench",
        idempotency_key=uuid4(),
        vehicle_id="demo",
        metric="temperature",
        value=21.5,
        unit="C",
        observed_at=observed_at,
        received_at=observed_at,
        source="synthetic",
        quality="valid",
    )


def test_user_identity_and_vehicle_authorization(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("OCB_USER_CREDENTIALS_JSON", raising=False)
    assert client.get("/v1/user/identity").status_code == 503

    headers = _configure_user(monkeypatch)
    assert client.get("/v1/user/identity").status_code == 401
    identity = client.get("/v1/user/identity", headers=headers)
    assert identity.status_code == 200
    assert identity.json() == {"user_id": "owner"}
    assert client.get(
        "/v1/user/vehicles/other/telemetry?metric=temperature", headers=headers
    ).status_code == 403
    path = "/v1/user/vehicles/demo/telemetry?metric=temperature"
    assert client.get(path, headers=headers).status_code == 503

    engine = MagicMock()
    monkeypatch.setattr(app.state, "engine", engine, raising=False)
    monkeypatch.setattr("opencarbridge.api.read_history", lambda *args: [])
    page = client.get(path, headers=headers)
    assert page.status_code == 200
    assert page.json() == {"items": [], "next_cursor": None}
    assert client.get(
        "/v1/user/vehicles/demo/telemetry?metric=temperature&limit=101",
        headers=headers,
    ).status_code == 422


def test_vehicle_compatibility_authorization_and_storage(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    headers = _configure_user(monkeypatch)
    path = "/v1/user/vehicles/demo/compatibility"
    payload = {"attributes": {"ecu": "A"}}
    assert client.post(path, json=payload).status_code == 401
    assert client.post(
        "/v1/user/vehicles/other/compatibility", headers=headers, json=payload
    ).status_code == 403
    assert client.post(path, headers=headers, json={"attributes": {}}).status_code == 422
    assert client.post(
        path, headers=headers, json={"attributes": {"ecu": "A"}, "extra": True}
    ).status_code == 422
    for attributes in (
        {" ": "A"},
        {"x" * 129: "A"},
        {"ecu": "x" * 257},
    ):
        assert client.post(
            path, headers=headers, json={"attributes": attributes}
        ).status_code == 422

    monkeypatch.setattr(app.state, "engine", None, raising=False)
    unavailable = client.post(path, headers=headers, json=payload)
    assert unavailable.status_code == 503
    assert unavailable.json() == {"detail": "Storage unavailable"}

    monkeypatch.setattr(app.state, "engine", MagicMock(), raising=False)
    monkeypatch.setattr(
        "opencarbridge.api.compare_vehicle_profile",
        MagicMock(side_effect=SQLAlchemyError("private")),
    )
    failed = client.post(path, headers=headers, json=payload)
    assert failed.status_code == 503
    assert failed.json() == {"detail": "Storage unavailable"}


def test_vehicle_compatibility_response(monkeypatch: pytest.MonkeyPatch) -> None:
    headers = _configure_user(monkeypatch)
    monkeypatch.setattr(app.state, "engine", MagicMock(), raising=False)
    observed_at = datetime(2026, 12, 31, tzinfo=timezone.utc)
    capability = CapabilityEvidence(
        id=1,
        profile_revision_id=1,
        capability="coolant_temperature",
        status="validated",
        evidence={"test": "isolated bench"},
        validated_at=observed_at,
    )
    monkeypatch.setattr(
        "opencarbridge.api.compare_vehicle_profile",
        lambda *args: ProfileReport(
            comparison=Comparison("partial", ("firmware",), (), ("ecu_extra",)),
            revision=3,
            provenance={"source": "bench"},
            missing_evidence=(),
            evidence=(capability,),
        ),
    )

    response = client.post(
        "/v1/user/vehicles/demo/compatibility",
        headers=headers,
        json={"attributes": {"ecu": "A"}},
    )

    assert response.status_code == 200
    assert response.json() == {
        "status": "partial",
        "revision": 3,
        "missing": ["firmware"],
        "different": [],
        "extra": ["ecu_extra"],
        "provenance": {"source": "bench"},
        "missing_evidence": [],
        "evidence": [{
            "capability": "coolant_temperature",
            "status": "validated",
            "unit": None,
            "freshness_seconds": None,
            "evidence": {"test": "isolated bench"},
            "validated_at": "2026-12-31T00:00:00Z",
        }],
    }


def test_vehicle_capability_catalog(monkeypatch: pytest.MonkeyPatch) -> None:
    headers = _configure_user(monkeypatch)
    path = "/v1/user/vehicles/demo/capabilities"
    assert client.get(path, headers=headers).status_code == 503
    assert client.get(
        "/v1/user/vehicles/other/capabilities", headers=headers
    ).status_code == 403

    monkeypatch.setattr(app.state, "engine", MagicMock(), raising=False)
    compare_profile = MagicMock(side_effect=SQLAlchemyError("private"))
    monkeypatch.setattr("opencarbridge.api.compare_vehicle_profile", compare_profile)
    failed = client.get(path, headers=headers)
    assert failed.status_code == 503
    assert failed.json() == {"detail": "Storage unavailable"}

    capability = CapabilityEvidence(
        id=1,
        profile_revision_id=1,
        capability="coolant_temperature",
        status="unvalidated",
        unit="C",
        freshness_seconds=60,
        evidence={"reason": "bench validation pending"},
    )
    compare_profile.side_effect = None
    compare_profile.return_value = ProfileReport(
        comparison=Comparison("unknown", (), (), ()),
        revision=2,
        provenance={"source": "bench"},
        missing_evidence=("coolant_temperature",),
        evidence=(capability,),
    )
    response = client.get(path, headers=headers)
    assert response.status_code == 200
    assert response.json() == {
        "revision": 2,
        "provenance": {"source": "bench"},
        "items": [{
            "capability": "coolant_temperature",
            "status": "unvalidated",
            "unit": "C",
            "freshness_seconds": 60,
            "evidence": {"reason": "bench validation pending"},
            "validated_at": None,
        }],
    }

    compare_profile.return_value = ProfileReport(
        comparison=Comparison("unknown", (), (), ()),
        revision=None,
        provenance={},
        missing_evidence=(),
        evidence=(),
    )
    unknown = client.get(path, headers=headers)
    assert unknown.status_code == 200
    assert unknown.json() == {"revision": None, "provenance": {}, "items": []}


def test_history_keyset_pages(monkeypatch: pytest.MonkeyPatch) -> None:
    headers = _configure_user(monkeypatch)
    engine = MagicMock()
    monkeypatch.setattr(app.state, "engine", engine, raising=False)
    observed_at = datetime(2026, 12, 31, tzinfo=timezone.utc)
    first = _reading(9, observed_at)
    second = _reading(8, observed_at)
    read = MagicMock(side_effect=[[first, second], [second]])
    monkeypatch.setattr("opencarbridge.api.read_history", read)
    path = "/v1/user/vehicles/demo/telemetry?metric=temperature&limit=1"

    first_page = client.get(path, headers=headers)
    assert first_page.status_code == 200
    payload = first_page.json()
    assert len(payload["items"]) == 1
    assert payload["next_cursor"] is not None
    cursor = decode_cursor(payload["next_cursor"])
    assert cursor == (observed_at, 9)

    next_page = client.get(f"{path}&cursor={payload['next_cursor']}", headers=headers)
    assert next_page.status_code == 200
    assert next_page.json()["next_cursor"] is None
    assert read.call_args_list[1].args == (engine, "demo", "temperature", 2, cursor)


def test_history_storage_failures(monkeypatch: pytest.MonkeyPatch) -> None:
    headers = _configure_user(monkeypatch)
    monkeypatch.setattr(app.state, "engine", MagicMock(), raising=False)
    read = MagicMock(side_effect=SQLAlchemyError("private"))
    monkeypatch.setattr("opencarbridge.api.read_history", read)
    path = "/v1/user/vehicles/demo/telemetry?metric=temperature"
    unavailable = client.get(path, headers=headers)
    assert unavailable.status_code == 503
    assert unavailable.json() == {"detail": "Storage unavailable"}

    read.side_effect = None
    read.return_value = [
        _reading(None, datetime(2026, 12, 31, tzinfo=timezone.utc)),
        _reading(1, datetime(2026, 12, 30, tzinfo=timezone.utc)),
    ]
    invalid_row = client.get(f"{path}&limit=1", headers=headers)
    assert invalid_row.status_code == 503


def test_threshold_policy_routes(monkeypatch: pytest.MonkeyPatch) -> None:
    headers = _configure_user(monkeypatch)
    monkeypatch.setattr(app.state, "engine", None, raising=False)
    path = "/v1/user/vehicles/demo/thresholds/temperature"
    assert client.put(
        path,
        headers=headers,
        json={"code": "high_temperature", "upper": 100, "hysteresis": 5},
    ).status_code == 503

    engine = MagicMock()
    monkeypatch.setattr(app.state, "engine", engine, raising=False)
    row = MagicMock(
        metric="temperature",
        code="high_temperature",
        lower=None,
        upper=100.0,
        hysteresis=5.0,
        active=False,
        updated_at=datetime(2026, 12, 31, tzinfo=timezone.utc),
    )
    monkeypatch.setattr("opencarbridge.api.put_threshold", lambda *args: row)
    response = client.put(
        path,
        headers=headers,
        json={"code": "high_temperature", "upper": 100, "hysteresis": 5},
    )
    assert response.status_code == 200
    assert response.json()["code"] == "high_temperature"

    monkeypatch.setattr(
        "opencarbridge.api.evaluate_threshold_record",
        lambda *args: (True, True, object()),
    )
    evaluation = client.post(
        f"{path}/high_temperature/evaluate",
        headers=headers,
        json={"value": 101},
    )
    assert evaluation.status_code == 200
    assert evaluation.json()["active"] is True
    assert evaluation.json()["transitioned"] is True

    unauthorized_headers = _configure_user(monkeypatch)
    assert client.get(
        "/v1/user/vehicles/other/thresholds", headers=unauthorized_headers
    ).status_code == 403

    monkeypatch.setattr("opencarbridge.api.list_thresholds", lambda *args: ())
    assert client.get(
        "/v1/user/vehicles/demo/thresholds", headers=headers
    ).status_code == 200

    monkeypatch.setattr(
        "opencarbridge.api.list_thresholds",
        MagicMock(side_effect=SQLAlchemyError("private")),
    )
    assert client.get(
        "/v1/user/vehicles/demo/thresholds", headers=headers
    ).status_code == 503

    monkeypatch.setattr(
        "opencarbridge.api.put_threshold",
        MagicMock(side_effect=SQLAlchemyError("private")),
    )
    assert client.put(
        path,
        headers=headers,
        json={"code": "high_temperature", "upper": 100, "hysteresis": 5},
    ).status_code == 503

    assert client.put(
        path,
        headers=headers,
        json={"code": "invalid", "hysteresis": -1},
    ).status_code == 422

    monkeypatch.setattr(
        "opencarbridge.api.evaluate_threshold_record",
        MagicMock(side_effect=SQLAlchemyError("private")),
    )
    assert client.post(
        f"{path}/high_temperature/evaluate",
        headers=headers,
        json={"value": 101},
    ).status_code == 503

    monkeypatch.setattr(
        "opencarbridge.api.evaluate_threshold_record",
        lambda *args: (False, False, None),
    )
    monkeypatch.setattr("opencarbridge.api.list_thresholds", lambda *args: ())
    assert client.post(
        f"{path}/high_temperature/evaluate",
        headers=headers,
        json={"value": 101},
    ).status_code == 404

    monkeypatch.setattr(app.state, "engine", None, raising=False)
    assert client.get(
        "/v1/user/vehicles/demo/thresholds", headers=headers
    ).status_code == 503
    assert client.put(
        path,
        headers=headers,
        json={"code": "high_temperature", "upper": 100, "hysteresis": 5},
    ).status_code == 503
    assert client.post(
        f"{path}/high_temperature/evaluate",
        headers=headers,
        json={"value": 101},
    ).status_code == 503

    assert client.put(
        "/v1/user/vehicles/other/thresholds/temperature",
        headers=headers,
        json={"code": "high_temperature", "upper": 100, "hysteresis": 5},
    ).status_code == 403
    assert client.post(
        "/v1/user/vehicles/other/thresholds/temperature/high_temperature/evaluate",
        headers=headers,
        json={"value": 101},
    ).status_code == 403

    engine = MagicMock()
    monkeypatch.setattr(app.state, "engine", engine, raising=False)
    monkeypatch.setattr(
        "opencarbridge.api.evaluate_threshold_record",
        MagicMock(side_effect=ValueError("invalid threshold")),
    )
    assert client.post(
        f"{path}/high_temperature/evaluate",
        headers=headers,
        json={"value": 101},
    ).status_code == 422

    matching_row = MagicMock(metric="temperature", code="high_temperature")
    monkeypatch.setattr(
        "opencarbridge.api.evaluate_threshold_record",
        lambda *args: (False, False, None),
    )
    monkeypatch.setattr(
        "opencarbridge.api.list_thresholds",
        lambda *args: (matching_row,),
    )
    assert client.post(
        f"{path}/high_temperature/evaluate",
        headers=headers,
        json={"value": 101},
    ).status_code == 200


def test_admin_profile_submission_routes(monkeypatch: pytest.MonkeyPatch) -> None:
    token = "profile-admin"
    monkeypatch.setenv(
        "OCB_ADMIN_CREDENTIALS_JSON",
        json.dumps([{
            "admin_id": "maintainer",
            "token_sha256": hashlib.sha256(token.encode()).hexdigest(),
        }]),
    )
    headers = {"Authorization": f"Bearer {token}"}
    payload = {
        "variant_id": "pajero",
        "revision": 2,
        "attributes": {"ecu": "A"},
        "required_capabilities": ["telemetry"],
        "provenance": {"source": "isolated bench"},
    }
    assert client.post(
        "/v1/admin/profile-submissions", json=payload
    ).status_code == 401

    monkeypatch.setattr(app.state, "engine", None, raising=False)
    assert client.post(
        "/v1/admin/profile-submissions", headers=headers, json=payload
    ).status_code == 503

    engine = MagicMock()
    monkeypatch.setattr(app.state, "engine", engine, raising=False)
    row = MagicMock(
        id=7,
        variant_id="pajero",
        revision=2,
        status="submitted",
        submitted_by="maintainer",
        submitted_at=datetime(2026, 12, 31, tzinfo=timezone.utc),
    )
    monkeypatch.setattr("opencarbridge.api.submit_profile", lambda *args: row)
    submitted = client.post(
        "/v1/admin/profile-submissions", headers=headers, json=payload
    )
    assert submitted.status_code == 200
    assert submitted.json()["id"] == 7

    monkeypatch.setattr(
        "opencarbridge.api.review_profile",
        lambda *args: MagicMock(
            id=7,
            variant_id="pajero",
            revision=2,
            status="approved",
            submitted_by="maintainer",
            submitted_at=datetime(2026, 12, 31, tzinfo=timezone.utc),
        ),
    )
    review = client.post(
        "/v1/admin/profile-submissions/7/review",
        headers=headers,
        json={"status": "approved"},
    )
    assert review.status_code == 200
    assert review.json()["status"] == "approved"

    monkeypatch.setattr(
        "opencarbridge.api.submit_profile",
        MagicMock(side_effect=ValueError("Profile submission already exists")),
    )
    assert client.post(
        "/v1/admin/profile-submissions", headers=headers, json=payload
    ).status_code == 409

    monkeypatch.setattr(
        "opencarbridge.api.submit_profile",
        MagicMock(side_effect=SQLAlchemyError("private")),
    )
    assert client.post(
        "/v1/admin/profile-submissions", headers=headers, json=payload
    ).status_code == 503

    monkeypatch.setattr(
        "opencarbridge.api.review_profile",
        MagicMock(side_effect=ValueError("already reviewed")),
    )
    assert client.post(
        "/v1/admin/profile-submissions/7/review",
        headers=headers,
        json={"status": "approved"},
    ).status_code == 409

    monkeypatch.setattr(
        "opencarbridge.api.review_profile",
        lambda *args: None,
    )
    assert client.post(
        "/v1/admin/profile-submissions/7/review",
        headers=headers,
        json={"status": "approved"},
    ).status_code == 404

    monkeypatch.setattr(
        "opencarbridge.api.review_profile",
        MagicMock(side_effect=SQLAlchemyError("private")),
    )
    assert client.post(
        "/v1/admin/profile-submissions/7/review",
        headers=headers,
        json={"status": "approved"},
    ).status_code == 503

    monkeypatch.setattr(app.state, "engine", None, raising=False)
    assert client.post(
        "/v1/admin/profile-submissions/7/review",
        headers=headers,
        json={"status": "approved"},
    ).status_code == 503
