from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database.connection import get_db
from app.database.models.club import Club
from app.database.models.user import User
from app.database.models.event import Event
from app.schemas.club import ClubCreate, ClubUpdate, ClubResponse
from app.security import require_role, get_current_user


router = APIRouter(prefix="/clubs", tags=["Clubs"])


# CREATE a club
@router.post(
    "/",
    response_model=ClubResponse,
    status_code=status.HTTP_201_CREATED
)
def create_club(
    club_data: ClubCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("organizer", "admin"))
):
    existing_club = db.query(Club).filter(
        Club.name == club_data.name
    ).first()

    if existing_club:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A club with this name already exists"
        )

    new_club = Club(
        **club_data.model_dump(),
        owner_id=current_user.id
    )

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
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("organizer", "admin"))
):
    club = db.query(Club).filter(Club.id == club_id).first()

    if club is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Club not found"
        )

    # Only the owner or an admin can update the club
    if club.owner_id != current_user.id and current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only update your own clubs"
        )

    update_data = club_data.model_dump(exclude_unset=True)

    if "name" in update_data and update_data["name"] is None:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Club name cannot be null"
        )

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
def delete_club(
    club_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("organizer", "admin"))
):
    club = db.query(Club).filter(Club.id == club_id).first()

    if club is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Club not found"
        )

    # Only the owner or an admin can delete the club
    if (
        current_user.role != "admin"
        and (
            current_user.role != "organizer"
            or club.owner_id != current_user.id
        )
    ):
        raise HTTPException(
            status_code=403,
            detail="You do not have permission to delete this club"
        )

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

# FOLLOW a club
@router.post("/{club_id}/follow", status_code=status.HTTP_200_OK)
def follow_club(
    club_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    club = db.query(Club).filter(Club.id == club_id).first()

    if club is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Club not found"
        )

    if club in current_user.followed_clubs:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="You are already following this club"
        )

    current_user.followed_clubs.append(club)
    db.commit()

    return {"message": "Successfully followed club"}


# UNFOLLOW a club
@router.delete("/{club_id}/follow", status_code=status.HTTP_200_OK)
def unfollow_club(
    club_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    club = db.query(Club).filter(Club.id == club_id).first()

    if club is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Club not found"
        )

    if club not in current_user.followed_clubs:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="You are not following this club"
        )

    current_user.followed_clubs.remove(club)
    db.commit()

    return {"message": "Successfully unfollowed club"}


# GET clubs followed by the current user
@router.get("/me/following", response_model=list[ClubResponse])
def get_followed_clubs(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return current_user.followed_clubs