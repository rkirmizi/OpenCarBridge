import pytest

from opencarbridge.can import Frame
from opencarbridge.simulator import ReadOnlyAdapter, SyntheticAdapter


def test_repeatable_read_only_frames() -> None:
    adapter: ReadOnlyAdapter = SyntheticAdapter()
    expected = [
        Frame(0x100, b"\x00\x00"),
        Frame(0x100, b"\x01\x0a"),
        Frame(0x101, b"\x02\x14"),
    ]
    assert list(adapter.frames()) == expected
    assert list(adapter.frames()) == expected
    assert not hasattr(adapter, "send")


@pytest.mark.parametrize("identifier", [-1, 0x800])
def test_invalid_identifier(identifier: int) -> None:
    with pytest.raises(ValueError):
        Frame(identifier, b"")


def test_invalid_payload() -> None:
    with pytest.raises(ValueError):
        Frame(0x100, bytes(9))
