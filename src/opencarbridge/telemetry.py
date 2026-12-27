"""Synthetic read-only telemetry; not a vehicle protocol decoder."""
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from typing import Protocol

from opencarbridge.can import Frame


@dataclass(frozen=True)
class Reading:
    name: str
    value: float
    unit: str


class Adapter(Protocol):
    def decode(self, frame: Frame) -> Reading | None: ...


class SyntheticAdapter:
    def decode(self, frame: Frame) -> Reading | None:
        if frame.identifier != 1 or len(frame.data) != 2:
            return None
        return Reading("demo_temperature", int.from_bytes(frame.data, "big") / 10, "C")


def collect(frames: Iterable[Frame], adapter: Adapter) -> Iterator[Reading]:
    for frame in frames:
        reading = adapter.decode(frame)
        if reading is not None:
            yield reading
