from datetime import datetime, timezone
from unittest.mock import MagicMock
from uuid import uuid4

import pytest
from sqlalchemy.exc import SQLAlchemyError

from opencarbridge.models import TelemetryReading
from opencarbridge.storage import read_history, store_reading


@pytest.mark.parametrize(("inserted", "fail"), [(True, False), (False, False), (False, True)])
def test_store(monkeypatch: pytest.MonkeyPatch, inserted: bool, fail: bool) -> None:
    engine = MagicMock()
    context = MagicMock()
    session = context.__enter__.return_value
    result = MagicMock()
    result.scalar_one_or_none.return_value = 1 if inserted else None
    session.execute.return_value = result
    if fail:
        session.execute.side_effect = SQLAlchemyError("test")
    monkeypatch.setattr("opencarbridge.storage.transaction", lambda engine: context)
    now = datetime.now(timezone.utc)
    reading = TelemetryReading(
        device_id="bench", vehicle_id="demo", metric="temperature",
        idempotency_key=uuid4(),
        value=None, unit=None, observed_at=now, received_at=now,
        source="synthetic", quality="unavailable",
    )
    if fail:
        with pytest.raises(SQLAlchemyError):
            store_reading(engine, reading)
    else:
        assert store_reading(engine, reading) is inserted
    session.execute.assert_called_once()
    engine.dispose.assert_not_called()


@pytest.mark.parametrize("cursor", [None, (datetime(2026, 1, 1, tzinfo=timezone.utc), 7)])
def test_read_history(
    monkeypatch: pytest.MonkeyPatch,
    cursor: tuple[datetime, int] | None,
) -> None:
    session = MagicMock()
    session.__enter__.return_value = session
    session.execute.return_value.scalars.return_value.all.return_value = []
    monkeypatch.setattr("opencarbridge.storage.Session", lambda engine: session)
    engine = MagicMock()
    assert read_history(engine, "demo", "temperature", 11, cursor) == []
    statement = session.execute.call_args.args[0]
    compiled = statement.compile()
    assert compiled.params["vehicle_id"] == "demo"
    assert compiled.params["metric"] == "temperature"
    assert statement._limit_clause.value == 11
    session.__exit__.assert_called_once()
