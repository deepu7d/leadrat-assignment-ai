import uuid
from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import ConstructionStatus, PropertyType


class PropertyBase(BaseModel):
    name: str = Field(min_length=1, max_length=200, examples=["Prestige Lakeside Habitat"])
    location: str = Field(min_length=1, max_length=200, examples=["Whitefield, Bangalore"])
    price: Decimal = Field(ge=0, examples=[9500000], description="Price in INR")
    type: PropertyType
    saleable_area_sqft: int = Field(gt=0, examples=[1240])
    available_from: date
    description: str = Field(default="", max_length=4000)
    construction_status: ConstructionStatus


class PropertyCreate(PropertyBase):
    pass


class PropertyUpdate(BaseModel):
    """All fields optional - used by PATCH."""

    name: str | None = Field(default=None, min_length=1, max_length=200)
    location: str | None = Field(default=None, min_length=1, max_length=200)
    price: Decimal | None = Field(default=None, ge=0)
    type: PropertyType | None = None
    saleable_area_sqft: int | None = Field(default=None, gt=0)
    available_from: date | None = None
    description: str | None = Field(default=None, max_length=4000)
    construction_status: ConstructionStatus | None = None


class PropertyRead(PropertyBase):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    created_at: datetime
    updated_at: datetime
