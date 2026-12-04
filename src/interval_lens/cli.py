"""CSV loading and command-line interface."""

import argparse
import csv
import json
import sys
from pathlib import Path
from typing import Sequence

from interval_lens.analysis import find_conflicts, free_windows, peak_concurrency
from interval_lens.model import Interval

_REQUIRED_COLUMNS = {"name", "start", "end"}


def load_csv(path: Path) -> list[Interval]:
    """Read intervals from a CSV file and report malformed rows clearly."""
    intervals: list[Interval] = []
    try:
        with path.open("r", encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            if reader.fieldnames is None:
                raise ValueError("CSV file is empty or has no header")
            missing = _REQUIRED_COLUMNS.difference(reader.fieldnames)
            if missing:
                raise ValueError(f"missing required column(s): {', '.join(sorted(missing))}")

            for row in reader:
                line_number = reader.line_num
                try:
                    name = (row.get("name") or "").strip()
                    start_text = (row.get("start") or "").strip()
                    end_text = (row.get("end") or "").strip()
                    if not name:
                        raise ValueError("name is blank")
                    start = int(start_text)
                    end = int(end_text)
                    intervals.append(Interval(name, start, end))
                except (TypeError, ValueError) as error:
                    raise ValueError(f"invalid row at line {line_number}: {error}") from error
    except OSError as error:
        raise ValueError(f"cannot read {path}: {error}") from error
    return intervals


def build_parser() -> argparse.ArgumentParser:
    """Create the command-line argument parser."""
    parser = argparse.ArgumentParser(
        prog="interval-lens",
        description="Inspect overlaps and free windows in a CSV schedule.",
    )
    parser.add_argument("csv_file", type=Path, help="CSV with name,start,end columns")
    parser.add_argument("--horizon-start", required=True, type=int, help="inclusive horizon start")
    parser.add_argument("--horizon-end", required=True, type=int, help="exclusive horizon end")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Run the CLI and return an operating-system-style status code."""
    args = build_parser().parse_args(argv)
    try:
        intervals = load_csv(args.csv_file)
        peak = peak_concurrency(intervals)
        gaps = free_windows(intervals, args.horizon_start, args.horizon_end)
    except (ValueError, TypeError) as error:
        print(f"interval-lens: error: {error}", file=sys.stderr)
        return 2

    result = {
        "conflicts": [
            {"start": item.start, "end": item.end, "first": item.first, "second": item.second}
            for item in find_conflicts(intervals)
        ],
        "peak_concurrency": {"count": peak.count, "at": peak.at},
        "free_windows": [{"start": start, "end": end} for start, end in gaps],
    }
    print(json.dumps(result, indent=2))
    return 0
