import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class BrokerAgentBase(BaseModel):
    name: str = Field(min_length=1, max_length=200, examples=["Rohit Sharma"])
    phone_number: str = Field(min_length=6, max_length=20, examples=["+919812345670"])
    email: EmailStr = Field(examples=["rohit.sharma@example.com"])


class BrokerAgentCreate(BrokerAgentBase):
    pass


class BrokerAgentUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=200)
    phone_number: str | None = Field(default=None, min_length=6, max_length=20)
    email: EmailStr | None = None


class BrokerAgentRead(BrokerAgentBase):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    created_at: datetime
    updated_at: datetime
