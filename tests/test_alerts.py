from datetime import datetime, timezone

import pytest

from opencarbridge.alerts import (
    ThresholdPolicy,
    evaluate_threshold,
    preserve_oem_warning,
)

NOW = datetime(2026, 12, 31, tzinfo=timezone.utc)


@pytest.mark.parametrize(
    ("code", "lower", "upper", "hysteresis"),
    [
        ("", 10, None, 0),
        ("fuel", None, None, 0),
        ("fuel", 10, 10, 0),
        ("fuel", 10, 20, 5),
        ("fuel", 10, None, -1),
        ("fuel", float("inf"), None, 0),
    ],
)
def test_invalid_threshold_policy(
    code: str,
    lower: float | None,
    upper: float | None,
    hysteresis: float,
) -> None:
    with pytest.raises(ValueError):
        ThresholdPolicy(code, lower, upper, hysteresis)


def test_threshold_transitions_and_hysteresis() -> None:
    lower = ThresholdPolicy(code="low_fuel", lower=10, hysteresis=2)
    activated = evaluate_threshold(9, lower, False, NOW)
    assert activated is not None
    assert activated.source == "threshold"
    assert activated.active
    assert evaluate_threshold(11, lower, True, NOW) is None

    cleared = evaluate_threshold(12, lower, True, NOW)
    assert cleared is not None
    assert not cleared.active
    assert evaluate_threshold(10, lower, False, NOW) is None

    upper = ThresholdPolicy(code="high_temperature", upper=100, hysteresis=5)
    high = evaluate_threshold(101, upper, False, NOW)
    assert high is not None and high.active
    assert evaluate_threshold(96, upper, True, NOW) is None
    reset = evaluate_threshold(95, upper, True, NOW)
    assert reset is not None and not reset.active

    bounded = ThresholdPolicy(code="range", lower=0, upper=100, hysteresis=5)
    assert evaluate_threshold(101, bounded, False, NOW) is not None
    assert evaluate_threshold(50, bounded, True, NOW) is not None


def test_unavailable_values_do_not_clear_alert_and_invalid_values_fail() -> None:
    policy = ThresholdPolicy(code="low_fuel", lower=10)
    assert evaluate_threshold(None, policy, True, NOW) is None
    with pytest.raises(ValueError, match="finite"):
        evaluate_threshold(float("nan"), policy, False, NOW)


def test_oem_warnings_remain_distinct_from_thresholds() -> None:
    event = preserve_oem_warning("engine_temp", "critical", NOW, True)
    assert event.source == "oem"
    assert event.severity == "critical"
    assert event.active
    with pytest.raises(ValueError, match="cannot be empty"):
        preserve_oem_warning(" ", "warning", NOW, True)
