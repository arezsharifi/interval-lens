"""Algorithms for conflicts, concurrency, and unoccupied windows."""

from dataclasses import dataclass
from collections.abc import Iterable

from interval_lens.model import Interval


@dataclass(frozen=True, slots=True, order=True)
class Conflict:
    """The shared range of two overlapping intervals."""

    start: int
    end: int
    first: str
    second: str


@dataclass(frozen=True, slots=True)
class PeakLoad:
    """Maximum simultaneous interval count and its earliest tick."""

    count: int
    at: int | None


def find_conflicts(intervals: Iterable[Interval]) -> list[Conflict]:
    """Return every overlapping pair, ordered deterministically.

    Touching endpoints are not conflicts because intervals are half-open. The
    active-set scan emits each actual overlapping pair once.
    """
    ordered = sorted(intervals, key=lambda item: (item.start, item.end, item.name))
    active: list[Interval] = []
    conflicts: list[Conflict] = []

    for current in ordered:
        active = [item for item in active if item.end > current.start]
        for previous in active:
            conflicts.append(
                Conflict(
                    start=current.start,
                    end=min(previous.end, current.end),
                    first=previous.name,
                    second=current.name,
                )
            )
        active.append(current)

    return sorted(conflicts)


def peak_concurrency(intervals: Iterable[Interval]) -> PeakLoad:
    """Find the greatest number of simultaneous intervals.

    If multiple time ranges reach the maximum, ``at`` is the earliest tick at
    which that count begins. Empty input returns ``PeakLoad(0, None)``.
    """
    events: list[tuple[int, int]] = []
    for item in intervals:
        events.append((item.start, 1))
        events.append((item.end, -1))

    if not events:
        return PeakLoad(0, None)

    events.sort()
    current = 0
    maximum = 0
    earliest: int | None = None
    index = 0

    while index < len(events):
        tick = events[index][0]
        delta = 0
        while index < len(events) and events[index][0] == tick:
            delta += events[index][1]
            index += 1
        current += delta
        if current > maximum:
            maximum = current
            earliest = tick

    return PeakLoad(maximum, earliest)


def free_windows(
    intervals: Iterable[Interval], horizon_start: int, horizon_end: int
) -> list[tuple[int, int]]:
    """Return uncovered half-open ranges inside the requested horizon.

    Occupied intervals are clipped to the horizon, and adjacent occupied ranges
    are merged before gaps are calculated.
    """
    if isinstance(horizon_start, bool) or not isinstance(horizon_start, int):
        raise TypeError("horizon_start must be an integer")
    if isinstance(horizon_end, bool) or not isinstance(horizon_end, int):
        raise TypeError("horizon_end must be an integer")
    if horizon_end <= horizon_start:
        raise ValueError("horizon_end must be greater than horizon_start")

    clipped = sorted(
        (max(item.start, horizon_start), min(item.end, horizon_end))
        for item in intervals
        if item.start < horizon_end and item.end > horizon_start
    )

    free: list[tuple[int, int]] = []
    cursor = horizon_start
    for start, end in clipped:
        if start > cursor:
            free.append((cursor, start))
        cursor = max(cursor, end)
    if cursor < horizon_end:
        free.append((cursor, horizon_end))
    return free
