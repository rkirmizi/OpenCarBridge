import json

import pytest

from opencarbridge.__main__ import main
from opencarbridge.can import Frame
from opencarbridge.telemetry import Reading, SyntheticAdapter, collect


def test_collect() -> None:
    frames = [Frame(2, b""), Frame(1, b""), Frame(1, bytes([0, 215]))]
    assert list(collect(frames, SyntheticAdapter())) == [
        Reading("demo_temperature", 21.5, "C")
    ]


def test_cli(capsys: pytest.CaptureFixture[str]) -> None:
    main()
    assert json.loads(capsys.readouterr().out)[0]["value"] == 21.5
