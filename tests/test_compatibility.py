from opencarbridge.compatibility import Comparison, compare


def test_unknown() -> None:
    assert compare({}, None) == Comparison("unknown", (), (), ())
    assert compare({}, {}) == Comparison("unknown", (), (), ())


def test_exact() -> None:
    assert compare({"ecu": "A"}, {"ecu": "A"}) == Comparison("exact", (), (), ())


def test_partial() -> None:
    assert compare(
        {"ecu": "B", "extra": "1"}, {"ecu": "A", "firmware": "2"}
    ) == Comparison("partial", ("firmware",), ("ecu",), ("extra",))
