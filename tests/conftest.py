import pytest


@pytest.fixture(autouse=True)
def use_development_http(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("OCB_ENV", "development")
