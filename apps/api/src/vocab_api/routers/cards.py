from fastapi import APIRouter, status
from sqlalchemy import select

from vocab_api.deps import SessionDep, TodayDep, get_card_or_404
from vocab_api.models import Card
from vocab_api.schemas import CardIn, CardOut

router = APIRouter(prefix="/cards", tags=["cards"])


@router.post("", status_code=status.HTTP_201_CREATED)
def create_card(payload: CardIn, session: SessionDep, today: TodayDep) -> CardOut:
    # New cards are due right away. The date comes from the app's clock, not from the
    # database default, so the app and the database never disagree on what "today" is.
    card = Card(**payload.model_dump(), due_date=today)
    session.add(card)
    session.commit()
    session.refresh(card)  # reload values set by the database (id, created_at, defaults)
    return CardOut.model_validate(card)


@router.get("")
def list_cards(session: SessionDep) -> list[CardOut]:
    cards = session.scalars(select(Card).order_by(Card.id))
    return [CardOut.model_validate(card) for card in cards]


@router.get("/{card_id}")
def get_card(card_id: int, session: SessionDep) -> CardOut:
    return CardOut.model_validate(get_card_or_404(session, card_id))


@router.put("/{card_id}")
def update_card(card_id: int, payload: CardIn, session: SessionDep) -> CardOut:
    """Replace the content of a card. Its review schedule is kept."""
    card = get_card_or_404(session, card_id)
    for field, value in payload.model_dump().items():
        setattr(card, field, value)
    session.commit()
    session.refresh(card)
    return CardOut.model_validate(card)


@router.delete("/{card_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_card(card_id: int, session: SessionDep) -> None:
    card = get_card_or_404(session, card_id)
    session.delete(card)
    session.commit()
