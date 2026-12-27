import json
import runpy

import pytest


def test_module_entrypoint(capsys: pytest.CaptureFixture[str]) -> None:
    runpy.run_module('opencarbridge', run_name='__main__')
    assert json.loads(capsys.readouterr().out) == [
        {'name': 'demo_temperature', 'value': 21.5, 'unit': 'C'}
    ]
