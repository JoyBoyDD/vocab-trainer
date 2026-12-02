"""Daily review streak. Pure function: no database, no clock."""

from collections.abc import Set
from datetime import date, timedelta

ONE_DAY = timedelta(days=1)


def compute_streak(review_days: Set[date], today: date) -> int:
    """Number of consecutive days with at least one review, ending today.

    If there is no review yet today, the streak ending yesterday is still alive:
    it only breaks after a whole day without any review.
    """
    day = today if today in review_days else today - ONE_DAY
    streak = 0
    while day in review_days:
        streak += 1
        day -= ONE_DAY
    return streak
