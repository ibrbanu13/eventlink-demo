from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.database.models.user import User
from app.database.models.event import Event
from app.database.models.rsvp import RSVP
from app.schemas.event import EventResponse
from app.ai.recommendations import recommend_events


router = APIRouter(
    prefix="/recommendations",
    tags=["AI Recommendations"]
)


@router.get("/{user_id}", response_model=list[EventResponse])
def get_recommendations(
    user_id: int,
    db: Session = Depends(get_db),
    limit: int = Query(default=5, ge=1, le=20),
):
    user = db.query(User).filter(User.id == user_id).first()

    if user is None:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    events = db.query(Event).all()

    rsvps = db.query(RSVP).filter(
        RSVP.user_id == user_id,
        RSVP.status.in_(["confirmed", "attended"])
    ).all()

    return recommend_events(
        user_id=user_id,
        events=events,
        rsvps=rsvps,
        limit=limit
    )