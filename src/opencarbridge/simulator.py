"""Synthetic classic CAN frames; no physical bus or transmit interface."""
from collections.abc import Iterator
from typing import Protocol

from opencarbridge.can import Frame, replay


class ReadOnlyAdapter(Protocol):
    def frames(self) -> Iterator[Frame]: ...


class SyntheticAdapter:
    """Repeatable, fictional frames; identifiers are not OEM mappings."""

    def frames(self) -> Iterator[Frame]:
        return replay((
            Frame(0x100, bytes((0, 0))),
            Frame(0x100, bytes((1, 10))),
            Frame(0x101, bytes((2, 20))),
        ))
