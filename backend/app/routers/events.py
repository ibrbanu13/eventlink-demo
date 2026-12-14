
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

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


# GET all events
@router.get("/", response_model=list[EventResponse])
def get_events(db: Session = Depends(get_db)):

    return db.query(Event).all()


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
