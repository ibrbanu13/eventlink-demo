from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from datetime import datetime
from sqlalchemy import or_

from app.database.connection import get_db
from app.database.models.event import Event
from app.database.models.user import User
from app.database.models.club import Club
from app.schemas.event import EventCreate, EventUpdate, EventResponse
from app.security import require_role


router = APIRouter(prefix="/events", tags=["Events"])



# CREATE an event
@router.post("/", response_model=EventResponse, status_code=status.HTTP_201_CREATED)
def create_event(
    event: EventCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("organizer", "admin"))
):
    if event.club_id is not None:
        club = db.query(Club).filter(Club.id == event.club_id).first()
        if club is None:
            raise HTTPException(status_code=404, detail="Club not found")

    event_data = event.model_dump()
    event_data["organizer_id"] = current_user.id

    new_event = Event(**event_data)

    try:
        db.add(new_event)
        db.commit()
        db.refresh(new_event)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="Could not create event. Check the provided data."
        )

    return new_event


# GET all events with optional filtering and search
@router.get("/", response_model=list[EventResponse])
def get_events(
    category: str | None = None,
    location: str | None = None,
    date_from: datetime | None = None,
    date_to: datetime | None = None,
    keyword: str | None = None,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100),
    db: Session = Depends(get_db)
):
    
    if date_from and date_to and date_from > date_to:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="date_from cannot be later than date_to"
        )

    query = db.query(Event)

    # Filter by category (case-insensitive exact match)
    if category:
        query = query.filter(
            Event.category.ilike(category)
        )

    # Filter by location (partial match)
    if location:
        query = query.filter(
            Event.location.ilike(f"%{location}%")
        )

    # Filter by starting date
    if date_from:
        query = query.filter(Event.date >= date_from)

    # Filter by ending date
    if date_to:
        query = query.filter(Event.date <= date_to)

    # Search title and description
    if keyword:
        search_term = f"%{keyword}%"

        query = query.filter(
            or_(
                Event.title.ilike(search_term),
                Event.description.ilike(search_term)
            )
        )

    # Sort by event date and apply pagination
    events = query.order_by(
        Event.date.asc(),
        Event.id.asc()
    ).offset(skip).limit(limit).all()

    return events



# GET one event by ID
@router.get("/{event_id}", response_model=EventResponse)
def get_event(event_id: int, db: Session = Depends(get_db)):

    event = db.query(Event).filter(Event.id == event_id).first()

    if event is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found"
        )

    return event



# PARTIALLY UPDATE an event
@router.patch("/{event_id}", response_model=EventResponse)
def update_event(
    event_id: int,
    event_data: EventUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("organizer", "admin"))
):

    event = db.query(Event).filter(Event.id == event_id).first()

    if event is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found"
        )

    # Only the event owner or an admin can update it
    if event.organizer_id != current_user.id and current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only update your own events"
        )

    update_data = event_data.model_dump(exclude_unset=True)

    # Prevent changing event ownership through this endpoint
    if "organizer_id" in update_data:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Event ownership cannot be changed"
        )

    # Required database fields cannot be set to null
    required_fields = {
        "title", "description", "category",
        "location", "date", "capacity"
    }

    for field in required_fields:
        if field in update_data and update_data[field] is None:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"{field} cannot be null"
            )

    # Validate club ID if one is provided
    if update_data.get("club_id") is not None:
        club = db.query(Club).filter(
            Club.id == update_data["club_id"]
        ).first()

        if club is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Club not found"
            )

    for key, value in update_data.items():
        setattr(event, key, value)

    try:
        db.commit()
        db.refresh(event)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Could not update event. Check the provided data."
        )

    return event



# DELETE an event
@router.delete("/{event_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_event(
    event_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("organizer", "admin"))
):

    event = db.query(Event).filter(Event.id == event_id).first()

    if event is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found"
        )

    # Only the event owner or an admin can delete it
    if event.organizer_id != current_user.id and current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only delete your own events"
        )

    db.delete(event)
    db.commit()