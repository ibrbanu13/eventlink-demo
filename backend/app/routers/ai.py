from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.database.models.event import Event
from app.database.models.rsvp import RSVP
from app.database.models.user import User
from app.schemas.event import EventResponse

from app.ai.chatbot import answer_event_question
from app.ai.recommendations import recommend_events
from app.security import get_current_user


router = APIRouter(prefix="/ai", tags=["AI"])


class ChatRequest(BaseModel):
    question: str = Field(min_length=1)


class ChatResponse(BaseModel):
    answer: str


# CHATBOT
@router.post("/chat", response_model=ChatResponse)
def chat_with_ai(
    chat_data: ChatRequest,
    db: Session = Depends(get_db)
):
    events = db.query(Event).all()

    answer = answer_event_question(
        chat_data.question,
        events
    )

    return {"answer": answer}


# PERSONALIZED EVENT RECOMMENDATIONS
@router.get(
    "/recommendations",
    response_model=list[EventResponse]
)
def get_recommendations(
    limit: int = Query(default=5, ge=1, le=20),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    events = db.query(Event).all()

    rsvps = db.query(RSVP).filter(
        RSVP.user_id == current_user.id
    ).all()

    recommendations = recommend_events(
        user_id=current_user.id,
        events=events,
        rsvps=rsvps,
        limit=limit
    )

    return recommendations