"""Unit tests for the streak calculation: pure function, no database."""

from datetime import date, timedelta

from vocab_api.streak import compute_streak

TODAY = date(2026, 1, 10)


def days_ago(*offsets: int) -> set[date]:
    return {TODAY - timedelta(days=offset) for offset in offsets}


def test_no_reviews_means_no_streak() -> None:
    assert compute_streak(set(), TODAY) == 0


def test_reviewing_today_starts_a_streak() -> None:
    assert compute_streak(days_ago(0), TODAY) == 1


def test_consecutive_days_up_to_today() -> None:
    assert compute_streak(days_ago(0, 1, 2, 3), TODAY) == 4


def test_streak_is_still_alive_before_todays_review() -> None:
    # Reviewed yesterday and the day before, not yet today: the streak is not broken yet
    assert compute_streak(days_ago(1, 2), TODAY) == 2


def test_a_whole_day_without_review_breaks_the_streak() -> None:
    assert compute_streak(days_ago(2, 3, 4), TODAY) == 0


def test_only_the_days_after_the_last_gap_count() -> None:
    assert compute_streak(days_ago(0, 1, 3, 4, 5), TODAY) == 2
