import uuid
from datetime import date
from decimal import Decimal

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy import Select, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import Pagination, Sorting, apply_sorting, get_or_404, paginate
from app.db.session import get_session
from app.models.enums import ConstructionStatus, PropertyType
from app.models.property import Property
from app.schemas.common import Page
from app.schemas.property import PropertyCreate, PropertyRead, PropertyUpdate

router = APIRouter(prefix="/properties", tags=["properties"])

SORTABLE = {
    "name": Property.name,
    "location": Property.location,
    "price": Property.price,
    "type": Property.type,
    "saleable_area_sqft": Property.saleable_area_sqft,
    "available_from": Property.available_from,
    "construction_status": Property.construction_status,
    "created_at": Property.created_at,
    "updated_at": Property.updated_at,
}


class PropertyFilters:
    """Every field of `properties` is filterable. Repeat `type=`/`construction_status=` for OR."""

    def __init__(
        self,
        q: str | None = Query(None, description="Free text over name, location and description"),
        name: str | None = Query(None, description="Case-insensitive contains"),
        location: str | None = Query(None, description="Case-insensitive contains"),
        type: list[PropertyType] | None = Query(None, description="Repeatable"),
        construction_status: list[ConstructionStatus] | None = Query(None, description="Repeatable"),
        price_min: Decimal | None = Query(None, ge=0),
        price_max: Decimal | None = Query(None, ge=0),
        area_min: int | None = Query(None, ge=0, description="saleable_area_sqft >= area_min"),
        area_max: int | None = Query(None, ge=0, description="saleable_area_sqft <= area_max"),
        available_from_after: date | None = Query(None, description="available_from >= this date"),
        available_from_before: date | None = Query(None, description="available_from <= this date"),
    ) -> None:
        self.q = q
        self.name = name
        self.location = location
        self.type = type
        self.construction_status = construction_status
        self.price_min = price_min
        self.price_max = price_max
        self.area_min = area_min
        self.area_max = area_max
        self.available_from_after = available_from_after
        self.available_from_before = available_from_before

    def apply(self, stmt: Select) -> Select:
        if self.q:
            like = f"%{self.q}%"
            stmt = stmt.where(
                or_(
                    Property.name.ilike(like),
                    Property.location.ilike(like),
                    Property.description.ilike(like),
                )
            )
        if self.name:
            stmt = stmt.where(Property.name.ilike(f"%{self.name}%"))
        if self.location:
            stmt = stmt.where(Property.location.ilike(f"%{self.location}%"))
        if self.type:
            stmt = stmt.where(Property.type.in_(self.type))
        if self.construction_status:
            stmt = stmt.where(Property.construction_status.in_(self.construction_status))
        if self.price_min is not None:
            stmt = stmt.where(Property.price >= self.price_min)
        if self.price_max is not None:
            stmt = stmt.where(Property.price <= self.price_max)
        if self.area_min is not None:
            stmt = stmt.where(Property.saleable_area_sqft >= self.area_min)
        if self.area_max is not None:
            stmt = stmt.where(Property.saleable_area_sqft <= self.area_max)
        if self.available_from_after is not None:
            stmt = stmt.where(Property.available_from >= self.available_from_after)
        if self.available_from_before is not None:
            stmt = stmt.where(Property.available_from <= self.available_from_before)
        return stmt


@router.get(
    "",
    response_model=Page[PropertyRead],
    summary="List properties",
    description=(
        "Filterable, sortable and optionally paginated list of properties.\n\n"
        f"Sortable fields: `{'`, `'.join(sorted(SORTABLE))}`."
    ),
)
async def list_properties(
    filters: PropertyFilters = Depends(),
    pagination: Pagination = Depends(),
    sorting: Sorting = Depends(),
    session: AsyncSession = Depends(get_session),
) -> dict:
    stmt = filters.apply(select(Property))
    stmt = apply_sorting(stmt, sorting, SORTABLE, default_field="created_at")
    return await paginate(session, stmt, pagination)


@router.post("", response_model=PropertyRead, status_code=status.HTTP_201_CREATED)
async def create_property(
    payload: PropertyCreate,
    session: AsyncSession = Depends(get_session),
) -> Property:
    obj = Property(**payload.model_dump())
    session.add(obj)
    await session.commit()
    await session.refresh(obj)
    return obj


@router.get("/{property_id}", response_model=PropertyRead)
async def get_property(
    property_id: uuid.UUID,
    session: AsyncSession = Depends(get_session),
) -> Property:
    return await get_or_404(session, Property, property_id, "Property")


@router.patch("/{property_id}", response_model=PropertyRead)
async def update_property(
    property_id: uuid.UUID,
    payload: PropertyUpdate,
    session: AsyncSession = Depends(get_session),
) -> Property:
    obj = await get_or_404(session, Property, property_id, "Property")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(obj, field, value)
    await session.commit()
    await session.refresh(obj)
    return obj


@router.delete("/{property_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_property(
    property_id: uuid.UUID,
    session: AsyncSession = Depends(get_session),
) -> Response:
    obj = await get_or_404(session, Property, property_id, "Property")
    await session.delete(obj)
    await session.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
