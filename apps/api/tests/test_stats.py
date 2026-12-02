"""Integration tests for GET /stats/streak."""

from typing import Any

from fastapi.testclient import TestClient

from tests.conftest import FakeClock


def create_card(client: TestClient, word: str = "harsh") -> int:
    response = client.post("/cards", json={"word": word, "meaning": "dur"})
    assert response.status_code == 201, response.text
    card_id: int = response.json()["id"]
    return card_id


def review(client: TestClient, card_id: int, grade: int = 4) -> None:
    response = client.post(f"/cards/{card_id}/review", json={"grade": grade})
    assert response.status_code == 200, response.text


def streak(client: TestClient) -> dict[str, Any]:
    response = client.get("/stats/streak")
    assert response.status_code == 200, response.text
    body: dict[str, Any] = response.json()
    return body


def test_no_streak_at_start(client: TestClient, clock: FakeClock) -> None:
    assert streak(client) == {"current": 0, "reviewed_today": False}


def test_a_review_today_starts_the_streak(client: TestClient, clock: FakeClock) -> None:
    review(client, create_card(client))

    assert streak(client) == {"current": 1, "reviewed_today": True}


def test_several_reviews_on_the_same_day_count_once(client: TestClient, clock: FakeClock) -> None:
    first, second = create_card(client, "harsh"), create_card(client, "fade")
    review(client, first)
    review(client, second)

    assert streak(client)["current"] == 1


def test_failed_reviews_count_too(client: TestClient, clock: FakeClock) -> None:
    review(client, create_card(client), grade=0)

    assert streak(client)["current"] == 1


def test_streak_grows_day_after_day(client: TestClient, clock: FakeClock) -> None:
    card_id = create_card(client)
    for _ in range(3):
        review(client, card_id)
        clock.advance(days=1)
    review(client, card_id)

    assert streak(client) == {"current": 4, "reviewed_today": True}


def test_next_morning_the_streak_is_kept_but_not_done_yet(
    client: TestClient, clock: FakeClock
) -> None:
    review(client, create_card(client))

    clock.advance(days=1)

    assert streak(client) == {"current": 1, "reviewed_today": False}


def test_missing_a_day_resets_the_streak(client: TestClient, clock: FakeClock) -> None:
    card_id = create_card(client)
    review(client, card_id)
    clock.advance(days=2)

    assert streak(client)["current"] == 0

    review(client, card_id)
    assert streak(client)["current"] == 1


def test_deleting_a_card_keeps_the_streak(client: TestClient, clock: FakeClock) -> None:
    card_id = create_card(client)
    review(client, card_id)

    client.delete(f"/cards/{card_id}")

    assert streak(client)["current"] == 1
