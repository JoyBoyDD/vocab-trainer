"""Integration tests for TSV import and JSON backup (export / restore)."""

from typing import Any

from fastapi.testclient import TestClient

from tests.conftest import FakeClock
from tests.test_importers import SAMPLE_FILE


def upload_tsv(client: TestClient, content: bytes) -> Any:
    return client.post("/import/tsv", files={"file": ("cards.txt", content, "text/plain")})


def card_words(client: TestClient) -> list[str]:
    return [card["word"] for card in client.get("/cards").json()]


# ---------- TSV import ----------


def test_import_sample_file(client: TestClient, clock: FakeClock) -> None:
    response = upload_tsv(client, SAMPLE_FILE.read_bytes())

    assert response.status_code == 200, response.text
    assert response.json() == {"imported": 24, "skipped_duplicates": 0}
    assert len(card_words(client)) == 24


def test_imported_cards_are_due_today(client: TestClient, clock: FakeClock) -> None:
    upload_tsv(client, b"harsh\tdur\nfade\ts'estomper\n")

    due = client.get("/reviews/due").json()

    assert [card["word"] for card in due] == ["harsh", "fade"]
    assert due[0]["due_date"] == "2026-01-10"


def test_importing_twice_skips_existing_words(client: TestClient, clock: FakeClock) -> None:
    upload_tsv(client, SAMPLE_FILE.read_bytes())

    response = upload_tsv(client, SAMPLE_FILE.read_bytes())

    assert response.json() == {"imported": 0, "skipped_duplicates": 24}
    assert len(card_words(client)) == 24


def test_duplicates_ignore_case_and_include_the_file_itself(
    client: TestClient, clock: FakeClock
) -> None:
    client.post("/cards", json={"word": "Harsh", "meaning": "dur"})

    response = upload_tsv(client, b"harsh\tdur\nfade\ts'estomper\nFADE\tpalir\n")

    assert response.json() == {"imported": 1, "skipped_duplicates": 2}
    assert card_words(client) == ["Harsh", "fade"]


def test_file_with_errors_imports_nothing(client: TestClient, clock: FakeClock) -> None:
    response = upload_tsv(client, b"harsh\tdur\nno tab here\nfade\t \n")

    assert response.status_code == 422
    errors = response.json()["detail"]["errors"]
    assert [error["line"] for error in errors] == [2, 3]
    assert card_words(client) == []


def test_file_with_utf8_bom_is_accepted(client: TestClient, clock: FakeClock) -> None:
    # Windows Notepad and Excel often add a byte order mark at the start of UTF-8 files
    response = upload_tsv(client, "﻿harsh\tdur\n".encode())

    assert response.status_code == 200
    assert card_words(client) == ["harsh"]


def test_file_not_in_utf8_is_rejected(client: TestClient, clock: FakeClock) -> None:
    response = upload_tsv(client, "réticent\treluctant".encode("latin-1"))

    assert response.status_code == 422
    assert "UTF-8" in response.json()["detail"]["message"]


def test_file_too_large_is_rejected(client: TestClient, clock: FakeClock) -> None:
    response = upload_tsv(client, b"a\tb\n" * 300_000)  # 1.2 MB

    assert response.status_code == 413
    assert card_words(client) == []


# ---------- JSON backup ----------


def test_export_contains_cards_and_their_schedule(client: TestClient, clock: FakeClock) -> None:
    card = client.post("/cards", json={"word": "harsh", "meaning": "dur"}).json()
    client.post(f"/cards/{card['id']}/review", json={"grade": 4})

    backup = client.get("/backup/export").json()

    assert backup["version"] == 1
    assert backup["exported_at"]
    [exported] = backup["cards"]
    assert exported["word"] == "harsh"
    assert exported["repetitions"] == 1
    assert exported["due_date"] == "2026-01-11"
    assert "id" not in exported  # ids are internal to the database


def test_restore_brings_back_exactly_the_exported_cards(
    client: TestClient, clock: FakeClock
) -> None:
    upload_tsv(client, SAMPLE_FILE.read_bytes())
    first = client.get("/cards").json()[0]
    client.post(f"/cards/{first['id']}/review", json={"grade": 5})
    backup = client.get("/backup/export").json()

    for card in client.get("/cards").json():
        client.delete(f"/cards/{card['id']}")
    response = client.post("/backup/restore", json=backup)

    assert response.status_code == 200, response.text
    assert response.json() == {"restored": 24}
    assert client.get("/backup/export").json()["cards"] == backup["cards"]


def test_restore_replaces_existing_cards(client: TestClient, clock: FakeClock) -> None:
    client.post("/cards", json={"word": "harsh", "meaning": "dur"})
    backup = client.get("/backup/export").json()
    client.post("/cards", json={"word": "added after the backup", "meaning": "x"})

    client.post("/backup/restore", json=backup)

    assert card_words(client) == ["harsh"]


def test_restore_rejects_unknown_backup_version(client: TestClient, clock: FakeClock) -> None:
    response = client.post(
        "/backup/restore", json={"version": 99, "exported_at": "2026-01-10T00:00:00Z", "cards": []}
    )

    assert response.status_code == 422


def test_invalid_backup_leaves_existing_cards_untouched(
    client: TestClient, clock: FakeClock
) -> None:
    client.post("/cards", json={"word": "harsh", "meaning": "dur"})
    backup = client.get("/backup/export").json()
    backup["cards"][0]["ease_factor"] = 0.5  # below the SM-2 minimum of 1.3

    response = client.post("/backup/restore", json=backup)

    assert response.status_code == 422
    assert card_words(client) == ["harsh"]
