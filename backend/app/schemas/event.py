
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class EventCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str
    category: str = Field(min_length=1, max_length=50)
    location: str = Field(min_length=1, max_length=255)
    date: datetime
    capacity: int = Field(gt=0)
    organizer_id: int
    club_id: int | None = None


class EventUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = None
    category: str | None = Field(default=None, min_length=1, max_length=50)
    location: str | None = Field(default=None, min_length=1, max_length=255)
    date: datetime | None = None
    capacity: int | None = Field(default=None, gt=0)
    club_id: int | None = None


class EventResponse(BaseModel):
    id: int
    title: str
    description: str
    category: str
    location: str
    date: datetime
    capacity: int
    organizer_id: int
    club_id: int | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
