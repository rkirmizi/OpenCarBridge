from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient

from opencarbridge.api import app


@pytest.mark.parametrize("configured", [False, True])
def test_lifespan(monkeypatch: pytest.MonkeyPatch, configured: bool) -> None:
    engine = MagicMock()
    factory = MagicMock(return_value=engine)
    monkeypatch.setattr("opencarbridge.api.make_engine", factory)
    monkeypatch.delenv("OCB_DATABASE_URL", raising=False)
    if configured:
        monkeypatch.setenv("OCB_DATABASE_URL", "test")
    with TestClient(app) as client:
        assert client.get("/health").status_code == 200
        assert client.get("/health").status_code == 200
        assert app.state.engine is (engine if configured else None)
        engine.dispose.assert_not_called()
    assert app.state.engine is None
    assert factory.call_count == int(configured)
    assert engine.dispose.call_count == int(configured)
