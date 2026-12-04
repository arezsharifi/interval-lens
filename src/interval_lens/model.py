"""Core immutable interval model."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Interval:
    """A named, non-empty half-open interval ``[start, end)``.

    Integer units are deliberately application-neutral: callers can use minutes,
    frames, byte offsets, or any other consistently measured tick.
    """

    name: str
    start: int
    end: int

    def __post_init__(self) -> None:
        if not isinstance(self.name, str) or not self.name.strip():
            raise ValueError("interval name must be a non-empty string")
        if isinstance(self.start, bool) or not isinstance(self.start, int):
            raise TypeError("start must be an integer")
        if isinstance(self.end, bool) or not isinstance(self.end, int):
            raise TypeError("end must be an integer")
        if self.end <= self.start:
            raise ValueError("end must be greater than start")
