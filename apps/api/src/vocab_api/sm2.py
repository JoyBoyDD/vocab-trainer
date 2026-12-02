"""SM-2 spaced repetition scheduling.

Pure functions only: no database, no clock. The caller turns `interval_days`
into a due date. Reference: https://super-memory.com/english/ol/sm2.htm

Variant used: the ease factor is updated after every review, including
failed ones, so cards that are often forgotten come back more often.
"""

import math
from dataclasses import dataclass

MIN_GRADE = 0
MAX_GRADE = 5
PASSING_GRADE = 3
DEFAULT_EASE_FACTOR = 2.5
MIN_EASE_FACTOR = 1.3


@dataclass(frozen=True)
class ReviewState:
    """Scheduling state of one card."""

    repetitions: int
    """Successful reviews in a row (reset to 0 on failure)."""

    interval_days: int
    """Days until the next review."""

    ease_factor: float
    """How fast intervals grow; lower means the card is harder."""


NEW_CARD = ReviewState(repetitions=0, interval_days=0, ease_factor=DEFAULT_EASE_FACTOR)


def review(state: ReviewState, grade: int) -> ReviewState:
    """Return the new state of a card after a review graded from 0 (blackout) to 5 (perfect)."""
    if not MIN_GRADE <= grade <= MAX_GRADE:
        raise ValueError(f"grade must be between {MIN_GRADE} and {MAX_GRADE}, got {grade}")

    if grade >= PASSING_GRADE:
        repetitions = state.repetitions + 1
        interval_days = _next_interval(state, repetitions)
    else:
        repetitions = 0
        interval_days = 1

    return ReviewState(
        repetitions=repetitions,
        interval_days=interval_days,
        ease_factor=_next_ease_factor(state.ease_factor, grade),
    )


def _next_interval(state: ReviewState, repetitions: int) -> int:
    if repetitions == 1:
        return 1
    if repetitions == 2:
        return 6
    return _round_half_up(state.interval_days * state.ease_factor)


def _next_ease_factor(ease_factor: float, grade: int) -> float:
    distance = MAX_GRADE - grade
    new_ease_factor = ease_factor + (0.1 - distance * (0.08 + distance * 0.02))
    return max(MIN_EASE_FACTOR, new_ease_factor)


def _round_half_up(value: float) -> int:
    # Python's round() uses banker's rounding (round(92.5) == 92); SM-2 expects 92.5 -> 93.
    return math.floor(value + 0.5)
