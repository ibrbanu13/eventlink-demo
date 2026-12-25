
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database.connection import get_db
from app.database.models.user import User
from app.schemas.user import UserCreate, UserResponse
from app.security import hash_password, require_role

from app.schemas.user import (
    UserCreate,
    UserResponse,
    OrganizerApplicationDecision,
)


router = APIRouter(prefix="/users", tags=["Users"])

# GET ALL sign in requests
@router.get(
    "/organizer-applications",
    response_model=list[UserResponse]
)
def get_organizer_applications(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("admin"))
):
    return (
        db.query(User)
        .filter(User.organizer_application_status == "pending")
        .order_by(User.created_at.asc())
        .all()
    )

# UPDATE sign in request of a user
@router.patch(
    "/organizer-applications/{user_id}",
    response_model=UserResponse
)
def review_organizer_application(
    user_id: int,
    decision: OrganizerApplicationDecision,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("admin"))
):
    user = db.query(User).filter(User.id == user_id).first()

    if user is None:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    if user.organizer_application_status != "pending":
        raise HTTPException(
            status_code=409,
            detail="This organizer application is no longer pending"
        )

    user.organizer_application_status = decision.decision

    if decision.decision == "approved":
        user.role = "organizer"

    db.commit()
    db.refresh(user)

    return user

# REGISTER a user
@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_user(user_data: UserCreate, db: Session = Depends(get_db)):

    existing_user = db.query(User).filter(
        User.email == user_data.email
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A user with this email already exists"
        )

    new_user = User(
        name=user_data.name,
        email=user_data.email,
        password_hash=hash_password(user_data.password),
        role="student",
        organizer_application_status=(
            "pending" if user_data.account_type == "organizer" else None
        )
    )

    try:
        db.add(new_user)
        db.commit()
        db.refresh(new_user)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Could not create user. The email may already be registered."
        )

    return new_user


# GET all users
@router.get("/", response_model=list[UserResponse])
def get_users(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("admin"))
):
    return db.query(User).all()


# GET one user by ID
@router.get("/{user_id}", response_model=UserResponse)
def get_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("admin"))
):
    user = db.query(User).filter(User.id == user_id).first()

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    return user