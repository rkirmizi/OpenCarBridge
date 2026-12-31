"""Separate OEM warnings from user-configured numeric threshold transitions."""
import math
from dataclasses import dataclass
from datetime import datetime
from typing import Literal

AlertSource = Literal["oem", "threshold"]
AlertSeverity = Literal["info", "warning", "critical"]


@dataclass(frozen=True)
class ThresholdPolicy:
    code: str
    lower: float | None = None
    upper: float | None = None
    hysteresis: float = 0.0

    def __post_init__(self) -> None:
        if not self.code.strip() or (self.lower is None and self.upper is None):
            raise ValueError("A threshold code and at least one bound are required")
        values = (self.lower, self.upper, self.hysteresis)
        if any(value is not None and not math.isfinite(value) for value in values):
            raise ValueError("Threshold values must be finite")
        if self.hysteresis < 0:
            raise ValueError("Hysteresis cannot be negative")
        if self.lower is not None and self.upper is not None:
            if self.lower >= self.upper or self.hysteresis * 2 >= self.upper - self.lower:
                raise ValueError("Threshold bounds leave no hysteresis range")


@dataclass(frozen=True)
class AlertEvent:
    code: str
    source: AlertSource
    severity: AlertSeverity
    observed_at: datetime
    active: bool


def evaluate_threshold(
    value: float | None,
    policy: ThresholdPolicy,
    was_active: bool,
    observed_at: datetime,
) -> AlertEvent | None:
    if value is None:
        return None
    if not math.isfinite(value):
        raise ValueError("Telemetry value must be finite")
    if was_active:
        remains_active = (
            policy.lower is not None and value < policy.lower + policy.hysteresis
        ) or (
            policy.upper is not None and value > policy.upper - policy.hysteresis
        )
        is_active = remains_active
    else:
        is_active = (
            (policy.lower is not None and value < policy.lower)
            or (policy.upper is not None and value > policy.upper)
        )
    if is_active == was_active:
        return None
    return AlertEvent(
        code=policy.code,
        source="threshold",
        severity="warning",
        observed_at=observed_at,
        active=is_active,
    )


def preserve_oem_warning(
    code: str,
    severity: AlertSeverity,
    observed_at: datetime,
    active: bool,
) -> AlertEvent:
    if not code.strip():
        raise ValueError("OEM warning code cannot be empty")
    return AlertEvent(
        code=code,
        source="oem",
        severity=severity,
        observed_at=observed_at,
        active=active,
    )
