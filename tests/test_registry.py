import pytest

from opencarbridge.registry import Registry, Vehicle


def test_registry() -> None:
    registry = Registry()
    vehicle = Vehicle("demo", "Synthetic", "Bench", 2026)
    assert registry.resolve("device") is None
    with pytest.raises(ValueError, match="Unknown vehicle"):
        registry.bind("device", "demo")
    registry.register(vehicle)
    with pytest.raises(ValueError, match="already registered"):
        registry.register(vehicle)
    registry.bind("device", "demo")
    with pytest.raises(ValueError, match="already bound"):
        registry.bind("device", "demo")
    assert registry.resolve("device") == vehicle
