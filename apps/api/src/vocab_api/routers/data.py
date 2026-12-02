"""Bulk data operations: TSV import and JSON backup (export / restore)."""

from datetime import UTC, datetime

from fastapi import APIRouter, HTTPException, UploadFile, status
from sqlalchemy import delete, select

from vocab_api.deps import SessionDep, TodayDep
from vocab_api.importers import parse_tsv
from vocab_api.models import Card
from vocab_api.schemas import Backup, BackupCard, ImportResult, RestoreResult

router = APIRouter(tags=["import and backup"])

# Protects the server from huge uploads. 1 MB is about 10,000 cards.
MAX_IMPORT_BYTES = 1_000_000


@router.post("/import/tsv")
def import_tsv(file: UploadFile, session: SessionDep, today: TodayDep) -> ImportResult:
    """Import cards from a TSV file. All or nothing: any invalid line rejects the whole file.

    Words that already exist (case-insensitive) are skipped, so importing twice is safe.
    """
    # Read one byte more than allowed: if we get it, the file is too large.
    content = file.file.read(MAX_IMPORT_BYTES + 1)
    if len(content) > MAX_IMPORT_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_CONTENT_TOO_LARGE,
            detail=f"File too large: the limit is {MAX_IMPORT_BYTES} bytes",
        )

    try:
        # "utf-8-sig" also removes the byte order mark some Windows editors add
        text = content.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail={"message": "The file must be encoded in UTF-8", "errors": []},
        ) from None

    result = parse_tsv(text)
    if result.errors:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail={
                "message": "Invalid lines: nothing was imported",
                "errors": [{"line": e.line, "message": e.message} for e in result.errors],
            },
        )

    known_words = {word.lower() for word in session.scalars(select(Card.word))}
    imported = skipped = 0
    for card in result.cards:
        key = card.word.lower()
        if key in known_words:
            skipped += 1
            continue
        session.add(Card(**card.model_dump(), due_date=today))
        known_words.add(key)  # also catches duplicates inside the file
        imported += 1
    session.commit()

    return ImportResult(imported=imported, skipped_duplicates=skipped)


@router.get("/backup/export")
def export_backup(session: SessionDep) -> Backup:
    """All cards with their review schedule, to save as a JSON file."""
    cards = session.scalars(select(Card).order_by(Card.id))
    return Backup(
        version=1,
        exported_at=datetime.now(UTC),
        cards=[BackupCard.model_validate(card) for card in cards],
    )


@router.post("/backup/restore")
def restore_backup(backup: Backup, session: SessionDep) -> RestoreResult:
    """Replace ALL cards with the ones in the backup, in a single transaction."""
    # Pydantic has already validated the whole file before this line runs:
    # an invalid backup is rejected with 422 and the existing cards are untouched.
    session.execute(delete(Card))
    session.add_all(Card(**card.model_dump()) for card in backup.cards)
    session.commit()  # both the delete and the inserts, or nothing if anything fails
    return RestoreResult(restored=len(backup.cards))
