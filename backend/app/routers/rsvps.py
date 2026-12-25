from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.database.models.rsvp import RSVP
from app.database.models.event import Event
from app.database.models.user import User

from app.schemas.rsvp import RSVPCreate, RSVPResponse

from app.security import get_current_user
from app.schemas.rsvp import RSVPAttendeeResponse


router = APIRouter(prefix="/rsvps", tags=["RSVPs"])


# REGISTER a user for an event
@router.post(
    "/events/{event_id}",
    response_model=RSVPResponse,
    status_code=status.HTTP_201_CREATED
)
def create_rsvp(
    event_id: int,
    rsvp_data: RSVPCreate,
    db: Session = Depends(get_db)
):
    # Check whether the event exists
    event = db.query(Event).filter(Event.id == event_id).first()

    if event is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found"
        )

    # Check whether the user exists
    user = db.query(User).filter(User.id == rsvp_data.user_id).first()

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    # Check for an existing RSVP
    existing_rsvp = db.query(RSVP).filter(
        RSVP.user_id == rsvp_data.user_id,
        RSVP.event_id == event_id
    ).first()

    if existing_rsvp:
        if existing_rsvp.status == "confirmed":
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="User is already registered for this event"
            )

        if existing_rsvp.status == "attended":
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="User has already attended this event"
            )

    # Count confirmed registrations
    confirmed_count = db.query(RSVP).filter(
        RSVP.event_id == event_id,
        RSVP.status == "confirmed"
    ).count()

    if confirmed_count >= event.capacity:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Event is full"
        )

    # Reactivate a cancelled RSVP instead of creating a duplicate
    if existing_rsvp:
        existing_rsvp.status = "confirmed"
        db.commit()
        db.refresh(existing_rsvp)
        return existing_rsvp

    # Create a new RSVP
    new_rsvp = RSVP(
        user_id=rsvp_data.user_id,
        event_id=event_id,
        status="confirmed"
    )

    db.add(new_rsvp)
    db.commit()
    db.refresh(new_rsvp)

    return new_rsvp


# GET all RSVPs
@router.get("/", response_model=list[RSVPResponse])
def get_rsvps(db: Session = Depends(get_db)):
    return db.query(RSVP).all()


# GET one RSVP by ID
@router.get("/{rsvp_id}", response_model=RSVPResponse)
def get_rsvp(rsvp_id: int, db: Session = Depends(get_db)):
    rsvp = db.query(RSVP).filter(RSVP.id == rsvp_id).first()

    if rsvp is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="RSVP not found"
        )

    return rsvp


# GET all RSVPs for an event
@router.get(
    "/events/{event_id}/registrations",
    response_model=list[RSVPAttendeeResponse]
)
def get_event_rsvps(
    event_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    event = db.query(Event).filter(Event.id == event_id).first()

    if event is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found"
        )

    # Admins can view every event's RSVP list.
    # Organizers can only view RSVP lists for their own events.
    if (
        current_user.role != "admin"
        and (
            current_user.role != "organizer"
            or event.organizer_id != current_user.id
        )
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to view these registrations"
        )

    registrations = (
        db.query(RSVP, User.name, User.email)
        .join(User, RSVP.user_id == User.id)
        .filter(RSVP.event_id == event_id)
        .all()
    )

    return [
        {
            "id": rsvp.id,
            "user_id": rsvp.user_id,
            "event_id": rsvp.event_id,
            "status": rsvp.status,
            "created_at": rsvp.created_at,
            "name": name,
            "email": email
        }
        for rsvp, name, email in registrations
    ]

# GET all RSVPs for a user
@router.get("/users/{user_id}", response_model=list[RSVPResponse])
def get_user_rsvps(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    return db.query(RSVP).filter(RSVP.user_id == user_id).all()


# CANCEL an RSVP (preserve the record)
@router.delete("/{rsvp_id}", response_model=RSVPResponse)
def cancel_rsvp(rsvp_id: int, db: Session = Depends(get_db)):
    rsvp = db.query(RSVP).filter(RSVP.id == rsvp_id).first()

    if rsvp is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="RSVP not found"
        )

    if rsvp.status == "cancelled":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="RSVP is already cancelled"
        )

    if rsvp.status == "attended":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cannot cancel an RSVP for an event already attended"
        )

    rsvp.status = "cancelled"

    db.commit()
    db.refresh(rsvp)

    return rsvp