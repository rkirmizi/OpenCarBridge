"""Validate published wire contracts and representative fixtures."""
import json
from pathlib import Path
from typing import Any

import pytest
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1] / "contracts"


def load(name: str) -> Any:
    return json.loads((ROOT / name).read_text())


@pytest.mark.parametrize("kind", ["telemetry", "alert"])
def test_contract(kind: str) -> None:
    schema = load(f"{kind}.schema.json")
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    for fixture in load("fixtures.json")[kind]:
        validator.validate(fixture)
        for patch in ({"version": 2}, {"observed_at": "bad"}, {"source": "unknown"}):
            assert not validator.is_valid({**fixture, **patch})
        assert not validator.is_valid({**fixture, "unexpected": True})
        assert not validator.is_valid({k: v for k, v in fixture.items() if k != "vehicle_id"})


@pytest.mark.parametrize(
    ("quality", "value", "expected"),
    [
        ("valid", 0, True),
        ("valid", False, True),
        ("valid", "demo", True),
        ("valid", None, False),
        ("unavailable", None, True),
        ("unavailable", 0, False),
        ("invalid", None, True),
        ("invalid", 12.6, False),
    ],
)
def test_telemetry_quality_value(
    quality: str, value: object, expected: bool
) -> None:
    validator = Draft202012Validator(load("telemetry.schema.json"))
    fixture = load("fixtures.json")["telemetry"][0]
    assert validator.is_valid({**fixture, "quality": quality, "value": value}) == expected
