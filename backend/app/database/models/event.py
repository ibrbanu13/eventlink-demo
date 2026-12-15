from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DateTime,
    ForeignKey,
    CheckConstraint
)
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

from app.database.base import Base


class Event(Base):
    __tablename__ = "events"

    __table_args__ = (
        CheckConstraint("capacity > 0", name="check_event_capacity"),
    )

    id = Column(Integer, primary_key=True, index=True)

    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)

    category = Column(String(50), nullable=False, index=True)

    location = Column(String(255), nullable=False)
    date = Column(DateTime(timezone=True), nullable=False, index=True)

    capacity = Column(Integer, nullable=False)

    organizer_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    club_id = Column(
        Integer,
        ForeignKey("clubs.id"),
        nullable=True
    )
    club = relationship("Club")


    created_at = Column(DateTime(timezone=True), server_default=func.now())

    organizer = relationship(
        "User",
        back_populates="organized_events"
    )

    rsvps = relationship(
        "RSVP",
        back_populates="event",
        cascade="all, delete-orphan"
    )