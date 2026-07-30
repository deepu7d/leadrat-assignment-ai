import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import SiteVisitStatus
from app.schemas.broker_agent import BrokerAgentRead
from app.schemas.property import PropertyRead


class SiteVisitBase(BaseModel):
    lead_id: uuid.UUID
    broker_id: uuid.UUID
    property_id: uuid.UUID | None = Field(
        default=None, description="Property the visit is for. Optional."
    )
    date: datetime = Field(
        description="Slot start, ISO-8601. Naive values are treated as UTC.",
        examples=["2026-08-14T10:30:00Z"],
    )
    notes: str | None = Field(default=None, max_length=4000)


class SiteVisitCreate(SiteVisitBase):
    pass


class SiteVisitUpdate(BaseModel):
    lead_id: uuid.UUID | None = None
    broker_id: uuid.UUID | None = None
    property_id: uuid.UUID | None = None
    date: datetime | None = None
    status: SiteVisitStatus | None = None
    notes: str | None = Field(default=None, max_length=4000)


class LeadSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    phone_number: str


class SiteVisitRead(SiteVisitBase):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    status: SiteVisitStatus
    lead: LeadSummary | None = None
    broker: BrokerAgentRead | None = None
    property: PropertyRead | None = None
    created_at: datetime
    updated_at: datetime
