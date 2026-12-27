from dataclasses import dataclass
from collections.abc import Iterator, Iterable


@dataclass(frozen=True)
class Frame:
    identifier: int
    data: bytes

    def __post_init__(self) -> None:
        if not 0 <= self.identifier <= 0x7FF:
            raise ValueError("Expected standard CAN identifier")
        if len(self.data) > 8:
            raise ValueError("Expected classic CAN payload")


def replay(frames: Iterable[Frame]) -> Iterator[Frame]:
    yield from frames
