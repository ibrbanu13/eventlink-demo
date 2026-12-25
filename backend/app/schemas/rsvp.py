from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr

class RSVPCreate(BaseModel):
    user_id: int


class RSVPResponse(BaseModel):
    id: int
    user_id: int
    event_id: int
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class RSVPAttendeeResponse(RSVPResponse):
    name: str
    email: EmailStr