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
    "/recommendations/{user_id}",
    response_model=list[EventResponse]
)
def get_recommendations(
    user_id: int,
    limit: int = Query(default=5, ge=1, le=20),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.id == user_id).first()

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    events = db.query(Event).all()
    rsvps = db.query(RSVP).filter(RSVP.user_id == user_id).all()

    recommendations = recommend_events(
        user_id=user_id,
        events=events,
        rsvps=rsvps,
        limit=limit
    )

    return recommendations