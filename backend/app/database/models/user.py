from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

from app.database.base import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)

    role = Column(String(20), nullable=False, default="student")

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    organizer_application_status = Column(
        String(20),
        nullable=True,
        default=None
    )

    organized_events = relationship(
        "Event",
        back_populates="organizer"
    )

    rsvps = relationship(
        "RSVP",
        back_populates="user",
        cascade="all, delete-orphan"
    )

    followed_clubs = relationship(
    "Club",
    secondary="club_followers",
    back_populates="followers"
)