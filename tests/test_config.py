import pytest

from opencarbridge.config import debug_enabled


def test_default(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("OCB_ENV", raising=False)
    monkeypatch.delenv("OCB_DEBUG", raising=False)
    assert not debug_enabled()


@pytest.mark.parametrize("environment,debug,expected", [
    ("development", "1", True),
    ("development", "0", False),
    ("production", "0", False),
])
def test_debug(monkeypatch: pytest.MonkeyPatch, environment: str, debug: str, expected: bool) -> None:
    monkeypatch.setenv("OCB_ENV", environment)
    monkeypatch.setenv("OCB_DEBUG", debug)
    assert debug_enabled() == expected


@pytest.mark.parametrize("environment,debug", [
    ("production", "1"), ("unknown", "0"), ("development", "yes"),
])
def test_invalid(monkeypatch: pytest.MonkeyPatch, environment: str, debug: str) -> None:
    monkeypatch.setenv("OCB_ENV", environment)
    monkeypatch.setenv("OCB_DEBUG", debug)
    with pytest.raises(ValueError):
        debug_enabled()
