import math
import uuid
from datetime import datetime, timezone
from typing import Any, Sequence

from fastapi import HTTPException, Query, status
from sqlalchemy import Select, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import InstrumentedAttribute

from app.core.config import settings
from app.db.base import Base


class Pagination:
    """Shared `?page=&page_size=&paginate=` dependency."""

    def __init__(
        self,
        page: int = Query(1, ge=1, description="1-based page number"),
        page_size: int = Query(
            settings.default_page_size,
            ge=1,
            le=settings.max_page_size,
            description="Rows per page",
        ),
        paginate: bool = Query(
            True,
            description="Set to false to return every matching row (pagination is optional)",
        ),
    ) -> None:
        self.page = page
        self.page_size = page_size
        self.paginate = paginate

    @property
    def offset(self) -> int:
        return (self.page - 1) * self.page_size


class Sorting:
    """Shared `?sort_by=&sort_order=` dependency. Allowed fields are per-resource."""

    def __init__(
        self,
        sort_by: str | None = Query(
            None, description="Field to sort on. See the endpoint description for allowed values."
        ),
        sort_order: str = Query(
            "asc", pattern="^(asc|desc|ASC|DESC)$", description="asc or desc"
        ),
    ) -> None:
        self.sort_by = sort_by
        self.sort_order = sort_order.lower()


def apply_sorting(
    stmt: Select,
    sorting: Sorting,
    sortable: dict[str, InstrumentedAttribute],
    default_field: str,
) -> Select:
    field_name = sorting.sort_by or default_field
    column = sortable.get(field_name)
    if column is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                f"Cannot sort on '{field_name}'. "
                f"Allowed values: {', '.join(sorted(sortable))}"
            ),
        )
    return stmt.order_by(column.desc() if sorting.sort_order == "desc" else column.asc())


async def paginate(
    session: AsyncSession,
    stmt: Select,
    pagination: Pagination,
) -> dict[str, Any]:
    """Runs a count query + the (optionally sliced) data query and builds the page envelope."""
    count_stmt = select(func.count()).select_from(stmt.order_by(None).subquery())
    total = int((await session.execute(count_stmt)).scalar_one())

    if pagination.paginate:
        stmt = stmt.offset(pagination.offset).limit(pagination.page_size)
        page, page_size = pagination.page, pagination.page_size
    else:
        page, page_size = 1, max(total, 1)

    rows: Sequence[Any] = (await session.execute(stmt)).scalars().unique().all()
    return {
        "items": list(rows),
        "total": total,
        "page": page,
        "page_size": page_size,
        "pages": math.ceil(total / page_size) if page_size else 0,
    }


async def get_or_404(
    session: AsyncSession,
    model: type[Base],
    obj_id: uuid.UUID,
    label: str,
) -> Any:
    obj = await session.get(model, obj_id)
    if obj is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=f"{label} {obj_id} not found"
        )
    return obj


def as_utc(value: datetime) -> datetime:
    """Treat naive datetimes as UTC so slot maths never mixes aware/naive values."""
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)
