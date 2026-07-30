import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.models.enums import LeadStatus
from app.schemas.property import PropertyRead


class LeadBase(BaseModel):
    name: str = Field(min_length=1, max_length=200, examples=["Ananya Iyer"])
    phone_number: str = Field(min_length=6, max_length=20, examples=["+919900112233"])
    email: EmailStr | None = None
    interested_property_id: uuid.UUID | None = None
    notes: str | None = Field(
        default=None,
        max_length=8000,
        description="Free text captured from the chat: budget, locality, BHK preference, etc.",
    )


class LeadCreate(LeadBase):
    status: LeadStatus = LeadStatus.NEW


class LeadUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=200)
    phone_number: str | None = Field(default=None, min_length=6, max_length=20)
    email: EmailStr | None = None
    interested_property_id: uuid.UUID | None = None
    status: LeadStatus | None = None
    notes: str | None = Field(default=None, max_length=8000)


class LeadRead(LeadBase):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    status: LeadStatus
    interested_property: PropertyRead | None = None
    created_at: datetime
    updated_at: datetime
