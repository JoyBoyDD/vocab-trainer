from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from vocab_api.db import get_session
from vocab_api.models import Card
from vocab_api.schemas import CardIn, CardOut

router = APIRouter(prefix="/cards", tags=["cards"])

# FastAPI calls get_session() for each request and passes the session to the route.
SessionDep = Annotated[Session, Depends(get_session)]


@router.post("", status_code=status.HTTP_201_CREATED)
def create_card(payload: CardIn, session: SessionDep) -> CardOut:
    card = Card(**payload.model_dump())
    session.add(card)
    session.commit()
    session.refresh(card)  # reload values set by the database (id, created_at)
    return CardOut.model_validate(card)


@router.get("")
def list_cards(session: SessionDep) -> list[CardOut]:
    cards = session.scalars(select(Card).order_by(Card.id))
    return [CardOut.model_validate(card) for card in cards]


@router.get("/{card_id}")
def get_card(card_id: int, session: SessionDep) -> CardOut:
    return CardOut.model_validate(_get_card_or_404(session, card_id))


@router.put("/{card_id}")
def update_card(card_id: int, payload: CardIn, session: SessionDep) -> CardOut:
    card = _get_card_or_404(session, card_id)
    for field, value in payload.model_dump().items():
        setattr(card, field, value)
    session.commit()
    session.refresh(card)
    return CardOut.model_validate(card)


@router.delete("/{card_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_card(card_id: int, session: SessionDep) -> None:
    card = _get_card_or_404(session, card_id)
    session.delete(card)
    session.commit()


def _get_card_or_404(session: Session, card_id: int) -> Card:
    card = session.get(Card, card_id)
    if card is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Card not found")
    return card
