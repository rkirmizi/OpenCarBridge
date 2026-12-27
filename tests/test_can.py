import pytest

from opencarbridge.can import Frame, replay


def test_replay() -> None:
    frames = [Frame(0, b""), Frame(0x7FF, bytes(8))]
    assert list(replay(frames)) == frames


@pytest.mark.parametrize("identifier", [-1, 0x800])
def test_invalid_identifier(identifier: int) -> None:
    with pytest.raises(ValueError):
        Frame(identifier, b"")


def test_invalid_payload() -> None:
    with pytest.raises(ValueError):
        Frame(0, bytes(9))
