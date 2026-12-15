from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database.connection import get_db
from app.database.models.club import Club
from app.database.models.user import User
from app.database.models.event import Event
from app.schemas.club import ClubCreate, ClubUpdate, ClubResponse


router = APIRouter(prefix="/clubs", tags=["Clubs"])


# CREATE a club
@router.post(
    "/",
    response_model=ClubResponse,
    status_code=status.HTTP_201_CREATED
)
def create_club(club_data: ClubCreate, db: Session = Depends(get_db)):

    # Check whether the owner exists
    owner = db.query(User).filter(
        User.id == club_data.owner_id
    ).first()

    if owner is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Club owner not found"
        )

    # Check for duplicate club names
    existing_club = db.query(Club).filter(
        Club.name == club_data.name
    ).first()

    if existing_club:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A club with this name already exists"
        )

    new_club = Club(**club_data.model_dump())

    try:
        db.add(new_club)
        db.commit()
        db.refresh(new_club)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Could not create club. The club name may already exist."
        )

    return new_club


# GET all clubs
@router.get("/", response_model=list[ClubResponse])
def get_clubs(db: Session = Depends(get_db)):
    return db.query(Club).all()


# GET one club by ID
@router.get("/{club_id}", response_model=ClubResponse)
def get_club(club_id: int, db: Session = Depends(get_db)):

    club = db.query(Club).filter(Club.id == club_id).first()

    if club is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Club not found"
        )

    return club


# UPDATE a club
@router.put("/{club_id}", response_model=ClubResponse)
def update_club(
    club_id: int,
    club_data: ClubUpdate,
    db: Session = Depends(get_db)
):

    club = db.query(Club).filter(Club.id == club_id).first()

    if club is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Club not found"
        )

    update_data = club_data.model_dump(exclude_unset=True)

    # The club name cannot be null
    if "name" in update_data and update_data["name"] is None:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Club name cannot be null"
        )

    # Check whether the new name belongs to another club
    if "name" in update_data:
        existing_club = db.query(Club).filter(
            Club.name == update_data["name"],
            Club.id != club_id
        ).first()

        if existing_club:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A club with this name already exists"
            )

    for key, value in update_data.items():
        setattr(club, key, value)

    try:
        db.commit()
        db.refresh(club)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Could not update club. The club name may already exist."
        )

    return club


# DELETE a club
@router.delete("/{club_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_club(club_id: int, db: Session = Depends(get_db)):

    club = db.query(Club).filter(Club.id == club_id).first()

    if club is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Club not found"
        )

    # Prevent deletion if events are associated with this club
    associated_events = db.query(Event).filter(
        Event.club_id == club_id
    ).count()

    if associated_events > 0:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cannot delete a club that has associated events"
        )

    db.delete(club)
    db.commit()