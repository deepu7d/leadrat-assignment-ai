from typing import Generic, TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T")


class Page(BaseModel, Generic[T]):
    """Envelope returned by every list endpoint."""

    items: list[T]
    total: int = Field(description="Total rows matching the filters, ignoring pagination")
    page: int
    page_size: int
    pages: int = Field(description="Total number of pages for the current page_size")


class Message(BaseModel):
    detail: str
