from typing import Any

from fastapi.testclient import TestClient

TO_COPE_WITH = {
    "word": "to cope with",
    "meaning": "faire face à",
    "example": "She had to cope with a lot of stress.",
}

# Checking the message distinguishes "card not found" from "route not found" (both are 404)
CARD_NOT_FOUND = {"detail": "Card not found"}


def create_card(client: TestClient, **overrides: Any) -> dict[str, Any]:
    response = client.post("/cards", json={**TO_COPE_WITH, **overrides})
    assert response.status_code == 201, response.text
    card: dict[str, Any] = response.json()
    return card


# ---------- create ----------


def test_create_card_returns_the_card_with_id_and_creation_date(client: TestClient) -> None:
    card = create_card(client)

    assert card["id"] == 1
    assert card["word"] == "to cope with"
    assert card["meaning"] == "faire face à"
    assert card["example"] == "She had to cope with a lot of stress."
    assert card["created_at"]


def test_create_card_without_example(client: TestClient) -> None:
    response = client.post("/cards", json={"word": "to sue", "meaning": "poursuivre en justice"})

    assert response.status_code == 201
    assert response.json()["example"] is None


def test_create_card_trims_surrounding_spaces(client: TestClient) -> None:
    card = create_card(client, word="  to sue  ", meaning=" poursuivre ")

    assert card["word"] == "to sue"
    assert card["meaning"] == "poursuivre"


def test_create_card_rejects_empty_word(client: TestClient) -> None:
    response = client.post("/cards", json={**TO_COPE_WITH, "word": "   "})

    assert response.status_code == 422


def test_create_card_rejects_missing_meaning(client: TestClient) -> None:
    response = client.post("/cards", json={"word": "to sue"})

    assert response.status_code == 422


def test_create_card_rejects_word_longer_than_200_characters(client: TestClient) -> None:
    response = client.post("/cards", json={**TO_COPE_WITH, "word": "a" * 201})

    assert response.status_code == 422


# ---------- read ----------


def test_list_cards_is_empty_at_start(client: TestClient) -> None:
    response = client.get("/cards")

    assert response.status_code == 200
    assert response.json() == []


def test_list_cards_returns_cards_in_creation_order(client: TestClient) -> None:
    create_card(client, word="first")
    create_card(client, word="second")

    words = [card["word"] for card in client.get("/cards").json()]

    assert words == ["first", "second"]


def test_get_card_by_id(client: TestClient) -> None:
    created = create_card(client)

    response = client.get(f"/cards/{created['id']}")

    assert response.status_code == 200
    assert response.json() == created


def test_get_unknown_card_returns_404(client: TestClient) -> None:
    response = client.get("/cards/999")

    assert response.status_code == 404
    assert response.json() == CARD_NOT_FOUND


# ---------- update ----------


def test_update_card_replaces_its_content(client: TestClient) -> None:
    created = create_card(client)

    response = client.put(
        f"/cards/{created['id']}",
        json={"word": "to cope", "meaning": "se débrouiller", "example": None},
    )

    assert response.status_code == 200
    updated = response.json()
    assert updated["word"] == "to cope"
    assert updated["meaning"] == "se débrouiller"
    assert updated["example"] is None
    assert updated["created_at"] == created["created_at"]


def test_update_unknown_card_returns_404(client: TestClient) -> None:
    response = client.put("/cards/999", json=TO_COPE_WITH)

    assert response.status_code == 404
    assert response.json() == CARD_NOT_FOUND


def test_update_card_validates_the_new_content(client: TestClient) -> None:
    created = create_card(client)

    response = client.put(f"/cards/{created['id']}", json={**TO_COPE_WITH, "word": ""})

    assert response.status_code == 422


# ---------- delete ----------


def test_delete_card(client: TestClient) -> None:
    created = create_card(client)

    response = client.delete(f"/cards/{created['id']}")

    assert response.status_code == 204
    assert client.get(f"/cards/{created['id']}").status_code == 404


def test_delete_unknown_card_returns_404(client: TestClient) -> None:
    response = client.delete("/cards/999")

    assert response.status_code == 404
    assert response.json() == CARD_NOT_FOUND
