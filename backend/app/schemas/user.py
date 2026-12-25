from typing import Literal
from pydantic import BaseModel, ConfigDict, EmailStr, Field

class OrganizerApplicationDecision(BaseModel):
    decision: Literal["approved", "rejected"]

class UserCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8)
    account_type: Literal["student", "organizer"] = "student"


class UserUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    email: EmailStr | None = None


class UserResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    role: str
    organizer_application_status: str | None = None

    model_config = ConfigDict(from_attributes=True)