# Interval Lens

Interval Lens is a small command-line tool for inspecting schedules represented as half-open intervals. Give it a CSV file of named intervals and a horizon, and it reports overlapping pairs, peak concurrency, and unoccupied windows.

It is designed as a practical introduction to interval algorithms: intervals are sorted for conflict detection, and grouped endpoint events are used to measure concurrency. The project uses only the Python standard library.

## Requirements

Python 3.11 or newer.

## Input format

CSV files must have `name`, `start`, and `end` columns. Times are integers in any consistent unit, such as minutes from the beginning of a day. Intervals include their start and exclude their end: `[start, end)`. Therefore, an interval ending at 20 does not conflict with one starting at 20.

A sample file is available at `examples/appointments.csv`.

## Install

From the project root, install the package in editable mode:

```bash
python -m pip install -e .
```

## Run

From the project root:

```bash
python -m interval_lens examples/appointments.csv --horizon-start 0 --horizon-end 100
```

The program prints JSON containing the conflicts, peak concurrency and its earliest time, and free windows within the requested horizon. Invalid input is reported on standard error with a nonzero exit status.

## Use as a library

```python
from interval_lens.analysis import find_conflicts, free_windows, peak_concurrency
from interval_lens.model import Interval

appointments = [
    Interval("setup", 10, 30),
    Interval("review", 25, 40),
]

print(find_conflicts(appointments))
print(peak_concurrency(appointments))
print(free_windows(appointments, 0, 50))
```

Intervals must have integer endpoints and a non-empty range. Free-window horizons must also be non-empty. Intervals outside the horizon are clipped for free-window calculations.

## Tests

Run the self-contained test suite with:

```text
python -m unittest discover -s tests
```

## License

This project is provided under the MIT License. See `LICENSE`.