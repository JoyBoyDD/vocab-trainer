from typing import Any

from fastapi.testclient import TestClient

from tests.conftest import FakeClock


def create_card(client: TestClient, word: str = "to cope with") -> dict[str, Any]:
    response = client.post("/cards", json={"word": word, "meaning": "faire face à"})
    assert response.status_code == 201, response.text
    card: dict[str, Any] = response.json()
    return card


def review(client: TestClient, card_id: int, grade: int) -> dict[str, Any]:
    response = client.post(f"/cards/{card_id}/review", json={"grade": grade})
    assert response.status_code == 200, response.text
    card: dict[str, Any] = response.json()
    return card


def due_words(client: TestClient) -> list[str]:
    response = client.get("/reviews/due")
    assert response.status_code == 200, response.text
    return [card["word"] for card in response.json()]


# ---------- new cards ----------


def test_new_card_has_default_schedule_and_is_due_today(
    client: TestClient, clock: FakeClock
) -> None:
    card = create_card(client)

    assert card["due_date"] == "2026-01-10"
    assert card["repetitions"] == 0
    assert card["interval_days"] == 0
    assert card["ease_factor"] == 2.5


def test_new_cards_are_listed_as_due(client: TestClient, clock: FakeClock) -> None:
    create_card(client, word="first")
    create_card(client, word="second")

    assert due_words(client) == ["first", "second"]


# ---------- reviewing ----------


def test_successful_review_schedules_the_card_for_tomorrow(
    client: TestClient, clock: FakeClock
) -> None:
    card = create_card(client)

    reviewed = review(client, card["id"], grade=4)

    assert reviewed["repetitions"] == 1
    assert reviewed["interval_days"] == 1
    assert reviewed["due_date"] == "2026-01-11"


def test_reviewed_card_is_no_longer_due_today(client: TestClient, clock: FakeClock) -> None:
    card = create_card(client)

    review(client, card["id"], grade=4)

    assert due_words(client) == []


def test_reviewed_card_is_due_again_on_its_due_date(client: TestClient, clock: FakeClock) -> None:
    card = create_card(client)
    review(client, card["id"], grade=4)

    clock.advance(days=1)

    assert due_words(client) == ["to cope with"]


def test_overdue_card_is_still_listed(client: TestClient, clock: FakeClock) -> None:
    card = create_card(client)
    review(client, card["id"], grade=4)

    clock.advance(days=30)

    assert due_words(client) == ["to cope with"]


def test_intervals_grow_with_successive_reviews(client: TestClient, clock: FakeClock) -> None:
    card = create_card(client)
    intervals = []
    for _ in range(3):
        reviewed = review(client, card["id"], grade=4)
        intervals.append(reviewed["interval_days"])
        clock.advance(days=reviewed["interval_days"])

    assert intervals == [1, 6, 15]


def test_failed_review_brings_the_card_back_tomorrow(client: TestClient, clock: FakeClock) -> None:
    card = create_card(client)
    review(client, card["id"], grade=5)
    clock.advance(days=1)

    reviewed = review(client, card["id"], grade=1)

    assert reviewed["repetitions"] == 0
    assert reviewed["interval_days"] == 1
    assert reviewed["due_date"] == "2026-01-12"


def test_due_cards_are_sorted_by_due_date_then_creation(
    client: TestClient, clock: FakeClock
) -> None:
    first = create_card(client, word="first")  # due 2026-01-10
    create_card(client, word="second")  # due 2026-01-10
    review(client, first["id"], grade=1)  # failed: first is now due 2026-01-11
    clock.advance(days=5)
    create_card(client, word="third")  # due 2026-01-15

    # The earliest due date comes first, even if the card was created later
    assert due_words(client) == ["second", "first", "third"]


# ---------- validation and errors ----------


def test_review_rejects_grade_above_five(client: TestClient, clock: FakeClock) -> None:
    card = create_card(client)

    response = client.post(f"/cards/{card['id']}/review", json={"grade": 6})

    assert response.status_code == 422


def test_review_rejects_negative_grade(client: TestClient, clock: FakeClock) -> None:
    card = create_card(client)

    response = client.post(f"/cards/{card['id']}/review", json={"grade": -1})

    assert response.status_code == 422


def test_review_requires_a_grade(client: TestClient, clock: FakeClock) -> None:
    card = create_card(client)

    response = client.post(f"/cards/{card['id']}/review", json={})

    assert response.status_code == 422


def test_review_unknown_card_returns_404(client: TestClient, clock: FakeClock) -> None:
    response = client.post("/cards/999/review", json={"grade": 4})

    assert response.status_code == 404
    assert response.json() == {"detail": "Card not found"}


def test_editing_a_card_keeps_its_schedule(client: TestClient, clock: FakeClock) -> None:
    card = create_card(client)
    reviewed = review(client, card["id"], grade=4)

    response = client.put(f"/cards/{card['id']}", json={"word": "to cope", "meaning": "gérer"})

    assert response.status_code == 200
    assert response.json()["due_date"] == reviewed["due_date"]
    assert response.json()["repetitions"] == reviewed["repetitions"]
