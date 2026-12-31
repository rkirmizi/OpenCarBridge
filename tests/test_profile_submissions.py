from unittest.mock import MagicMock

import pytest

from opencarbridge.profile_submissions import review_profile, submit_profile


def _session(monkeypatch: pytest.MonkeyPatch, session: MagicMock) -> MagicMock:
    session.__enter__.return_value = session
    session.begin.return_value = MagicMock()
    monkeypatch.setattr(
        "opencarbridge.profile_submissions.Session", lambda engine: session
    )
    return session


def test_submit_profile_rejects_duplicate(monkeypatch: pytest.MonkeyPatch) -> None:
    session = _session(monkeypatch, MagicMock())
    session.execute.return_value.scalars.return_value.first.return_value = object()
    with pytest.raises(ValueError, match="already exists"):
        submit_profile(
            MagicMock(), "pajero", 2, {"ecu": "A"}, ["telemetry"], {"source": "bench"},
            "admin",
        )


def test_submit_and_review_profile(monkeypatch: pytest.MonkeyPatch) -> None:
    session = _session(monkeypatch, MagicMock())
    session.execute.return_value.scalars.return_value.first.return_value = None
    submitted = submit_profile(
        MagicMock(), "pajero", 2, {"ecu": "A"}, ["telemetry"], {"source": "bench"},
        "admin",
    )
    assert submitted.status == "submitted"
    assert submitted.submitted_by == "admin"

    session.get.return_value = submitted
    approved = review_profile(MagicMock(), 1, "approved", "reviewer")
    assert approved is not None
    assert approved.status == "approved"
    assert approved.reviewed_by == "reviewer"

    session.get.return_value = submitted
    submitted.status = "approved"
    with pytest.raises(ValueError, match="already reviewed"):
        review_profile(MagicMock(), 1, "rejected", "reviewer")

    session.get.return_value = None
    assert review_profile(MagicMock(), 999, "approved", "reviewer") is None

    with pytest.raises(ValueError, match="Invalid profile review status"):
        review_profile(MagicMock(), 1, "invalid", "reviewer")
