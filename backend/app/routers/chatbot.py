from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.database.models.event import Event
from app.ai.chatbot import answer_event_question


router = APIRouter(
    prefix="/chatbot",
    tags=["AI Chatbot"]
)


class ChatRequest(BaseModel):
    question: str = Field(min_length=1, max_length=1000)


@router.post("/")
def chat_with_events(
    request: ChatRequest,
    db: Session = Depends(get_db)
):
    events = db.query(Event).all()

    answer = answer_event_question(
        question=request.question,
        events=events
    )

    return {"answer": answer}