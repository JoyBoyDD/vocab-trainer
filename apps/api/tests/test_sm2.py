import pytest

from vocab_api.sm2 import MIN_EASE_FACTOR, NEW_CARD, ReviewState, review


def review_many(state: ReviewState, grades: list[int]) -> list[ReviewState]:
    """Apply several reviews in a row and return every intermediate state."""
    states = []
    for grade in grades:
        state = review(state, grade)
        states.append(state)
    return states


def test_new_card_starts_with_default_values() -> None:
    assert ReviewState(repetitions=0, interval_days=0, ease_factor=2.5) == NEW_CARD


def test_first_success_schedules_next_review_in_one_day() -> None:
    state = review(NEW_CARD, grade=4)

    assert state.repetitions == 1
    assert state.interval_days == 1


def test_second_success_schedules_next_review_in_six_days() -> None:
    state = review(review(NEW_CARD, grade=4), grade=4)

    assert state.repetitions == 2
    assert state.interval_days == 6


def test_intervals_grow_by_the_ease_factor_after_the_second_success() -> None:
    # Grade 4 keeps the ease factor at 2.5: 6 * 2.5 = 15, 15 * 2.5 = 37.5 -> 38, 38 * 2.5 = 95
    states = review_many(NEW_CARD, [4, 4, 4, 4, 4])

    assert [s.interval_days for s in states] == [1, 6, 15, 38, 95]


def test_failure_resets_repetitions_and_interval() -> None:
    learned = review_many(NEW_CARD, [4, 4, 4])[-1]

    state = review(learned, grade=2)

    assert state.repetitions == 0
    assert state.interval_days == 1


def test_card_relearned_after_failure_restarts_at_one_then_six_days() -> None:
    states = review_many(NEW_CARD, [4, 4, 4, 1, 4, 4])

    assert [s.interval_days for s in states] == [1, 6, 15, 1, 1, 6]


@pytest.mark.parametrize(
    ("grade", "expected_ease_factor"),
    [
        (5, 2.6),  # perfect answer: easier
        (4, 2.5),  # correct with hesitation: unchanged
        (3, 2.36),  # correct with difficulty: harder
        (0, 1.7),  # blackout: much harder
    ],
)
def test_ease_factor_depends_on_grade(grade: int, expected_ease_factor: float) -> None:
    state = review(NEW_CARD, grade)

    assert state.ease_factor == pytest.approx(expected_ease_factor)


def test_ease_factor_never_goes_below_minimum() -> None:
    states = review_many(NEW_CARD, [0, 0, 0, 0, 0])

    assert states[-1].ease_factor == pytest.approx(MIN_EASE_FACTOR)


@pytest.mark.parametrize("grade", [-1, 6])
def test_grade_outside_zero_to_five_is_rejected(grade: int) -> None:
    with pytest.raises(ValueError, match="grade"):
        review(NEW_CARD, grade)


def test_review_does_not_modify_the_input_state() -> None:
    review(NEW_CARD, grade=5)

    assert ReviewState(repetitions=0, interval_days=0, ease_factor=2.5) == NEW_CARD
