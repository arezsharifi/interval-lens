import unittest

from interval_lens.analysis import Conflict, PeakLoad, find_conflicts, free_windows, peak_concurrency
from interval_lens.model import Interval


class IntervalAnalysisTests(unittest.TestCase):
    def test_conflicts_are_half_open_and_deterministic(self) -> None:
        intervals = [
            Interval("later", 5, 9),
            Interval("first", 1, 5),
            Interval("middle", 3, 7),
        ]
        self.assertEqual(
            find_conflicts(intervals),
            [
                Conflict(3, 5, "first", "middle"),
                Conflict(5, 7, "middle", "later"),
            ],
        )

    def test_duplicate_names_still_represent_distinct_intervals(self) -> None:
        result = find_conflicts([Interval("task", 0, 8), Interval("task", 2, 4)])
        self.assertEqual(result, [Conflict(2, 4, "task", "task")])

    def test_peak_concurrency_uses_earliest_maximum(self) -> None:
        intervals = [
            Interval("a", 0, 4),
            Interval("b", 1, 3),
            Interval("c", 5, 8),
            Interval("d", 6, 7),
        ]
        self.assertEqual(peak_concurrency(intervals), PeakLoad(2, 1))

    def test_peak_for_empty_input(self) -> None:
        self.assertEqual(peak_concurrency([]), PeakLoad(0, None))

    def test_free_windows_clip_and_merge(self) -> None:
        intervals = [
            Interval("outside", -5, 2),
            Interval("one", 4, 7),
            Interval("touching", 7, 9),
            Interval("outside-right", 18, 22),
        ]
        self.assertEqual(free_windows(intervals, 0, 20), [(2, 4), (9, 18)])

    def test_free_windows_for_no_appointments(self) -> None:
        self.assertEqual(free_windows([], 3, 9), [(3, 9)])

    def test_invalid_horizon_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            free_windows([], 4, 4)


if __name__ == "__main__":
    unittest.main()
