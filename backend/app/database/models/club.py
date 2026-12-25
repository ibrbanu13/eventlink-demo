from sqlalchemy import (
    Column, Integer, String, Text, ForeignKey, DateTime, Table
)
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

from app.database.base import Base


club_followers = Table(
    "club_followers",
    Base.metadata,
    Column(
        "user_id",
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        primary_key=True
    ),
    Column(
        "club_id",
        Integer,
        ForeignKey("clubs.id", ondelete="CASCADE"),
        primary_key=True
    )
)


class Club(Base):
    __tablename__ = "clubs"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String(100), unique=True, nullable=False)
    description = Column(Text, nullable=True)

    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    owner = relationship("User")

    followers = relationship(
        "User",
        secondary=club_followers,
        back_populates="followed_clubs"
    )