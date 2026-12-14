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


router = APIRouter(prefix="/events", tags=["Events"])


# CREATE an event
@router.post("/", response_model=EventResponse, status_code=status.HTTP_201_CREATED)
def create_event(event: EventCreate, db: Session = Depends(get_db)):

    # Check whether the organizer exists
    organizer = db.query(User).filter(User.id == event.organizer_id).first()

    if organizer is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Organizer not found"
        )

    # Check whether the club exists, if provided
    if event.club_id is not None:
        club = db.query(Club).filter(Club.id == event.club_id).first()

        if club is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Club not found"
            )

    new_event = Event(**event.model_dump())

    try:
        db.add(new_event)
        db.commit()
        db.refresh(new_event)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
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
    db: Session = Depends(get_db)
):

    event = db.query(Event).filter(Event.id == event_id).first()

    if event is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found"
        )

    update_data = event_data.model_dump(exclude_unset=True)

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
def delete_event(event_id: int, db: Session = Depends(get_db)):

    event = db.query(Event).filter(Event.id == event_id).first()

    if event is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found"
        )

    db.delete(event)
    db.commit()