"""Tools for analyzing schedules represented as integer intervals."""

from interval_lens.analysis import Conflict, PeakLoad, find_conflicts, free_windows, peak_concurrency
from interval_lens.model import Interval

__all__ = [
    "Conflict",
    "Interval",
    "PeakLoad",
    "find_conflicts",
    "free_windows",
    "peak_concurrency",
]
