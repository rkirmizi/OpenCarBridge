from datetime import datetime, timezone
from unittest.mock import MagicMock

import pytest
from sqlalchemy.exc import SQLAlchemyError

from opencarbridge.models import TelemetryReading
from opencarbridge.storage import store_reading


@pytest.mark.parametrize("fail", [False, True])
def test_store(monkeypatch: pytest.MonkeyPatch, fail: bool) -> None:
    engine = MagicMock()
    context = MagicMock()
    session = context.__enter__.return_value
    if fail:
        session.add.side_effect = SQLAlchemyError("test")
    monkeypatch.setattr("opencarbridge.storage.make_engine", lambda url: engine)
    monkeypatch.setattr("opencarbridge.storage.transaction", lambda engine: context)
    now = datetime.now(timezone.utc)
    reading = TelemetryReading(
        device_id="bench", vehicle_id="demo", metric="temperature",
        value=None, unit=None, observed_at=now, received_at=now,
        source="synthetic", quality="unavailable",
    )
    if fail:
        with pytest.raises(SQLAlchemyError):
            store_reading("test", reading)
    else:
        store_reading("test", reading)
    session.add.assert_called_once_with(reading)
    engine.dispose.assert_called_once()
