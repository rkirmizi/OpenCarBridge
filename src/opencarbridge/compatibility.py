"""Compare technical evidence without authorizing vehicle operations."""
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Literal

Status = Literal["exact", "partial", "unknown"]


@dataclass(frozen=True)
class Comparison:
    status: Status
    missing: tuple[str, ...]
    different: tuple[str, ...]
    extra: tuple[str, ...]


def compare(
    observed: Mapping[str, str], reference: Mapping[str, str] | None
) -> Comparison:
    if not reference:
        return Comparison("unknown", (), (), ())
    missing = tuple(sorted(reference.keys() - observed.keys()))
    extra = tuple(sorted(observed.keys() - reference.keys()))
    different = tuple(sorted(
        key for key in reference.keys() & observed.keys()
        if reference[key] != observed[key]
    ))
    status: Status = "partial" if missing or extra or different else "exact"
    return Comparison(status, missing, different, extra)
