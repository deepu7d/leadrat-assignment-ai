import uuid
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy import Select, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import Pagination, Sorting, apply_sorting, get_or_404, paginate
from app.db.session import get_session
from app.models.enums import LeadStatus
from app.models.lead import Lead
from app.models.property import Property
from app.schemas.common import Page
from app.schemas.lead import LeadCreate, LeadRead, LeadUpdate

router = APIRouter(prefix="/leads", tags=["leads"])

SORTABLE = {
    "name": Lead.name,
    "phone_number": Lead.phone_number,
    "email": Lead.email,
    "status": Lead.status,
    "created_at": Lead.created_at,
    "updated_at": Lead.updated_at,
}


class LeadFilters:
    def __init__(
        self,
        q: str | None = Query(None, description="Free text over name, phone_number, email, notes"),
        name: str | None = Query(None, description="Case-insensitive contains"),
        phone_number: str | None = Query(None, description="Case-insensitive contains"),
        email: str | None = Query(None, description="Case-insensitive contains"),
        status: list[LeadStatus] | None = Query(None, description="Repeatable"),
        interested_property_id: uuid.UUID | None = Query(None),
        has_interested_property: bool | None = Query(None),
        created_after: datetime | None = Query(None, description="created_at >= this timestamp"),
        created_before: datetime | None = Query(None, description="created_at <= this timestamp"),
    ) -> None:
        self.q = q
        self.name = name
        self.phone_number = phone_number
        self.email = email
        self.status = status
        self.interested_property_id = interested_property_id
        self.has_interested_property = has_interested_property
        self.created_after = created_after
        self.created_before = created_before

    def apply(self, stmt: Select) -> Select:
        if self.q:
            like = f"%{self.q}%"
            stmt = stmt.where(
                or_(
                    Lead.name.ilike(like),
                    Lead.phone_number.ilike(like),
                    Lead.email.ilike(like),
                    Lead.notes.ilike(like),
                )
            )
        if self.name:
            stmt = stmt.where(Lead.name.ilike(f"%{self.name}%"))
        if self.phone_number:
            stmt = stmt.where(Lead.phone_number.ilike(f"%{self.phone_number}%"))
        if self.email:
            stmt = stmt.where(Lead.email.ilike(f"%{self.email}%"))
        if self.status:
            stmt = stmt.where(Lead.status.in_(self.status))
        if self.interested_property_id:
            stmt = stmt.where(Lead.interested_property_id == self.interested_property_id)
        if self.has_interested_property is True:
            stmt = stmt.where(Lead.interested_property_id.is_not(None))
        if self.has_interested_property is False:
            stmt = stmt.where(Lead.interested_property_id.is_(None))
        if self.created_after:
            stmt = stmt.where(Lead.created_at >= self.created_after)
        if self.created_before:
            stmt = stmt.where(Lead.created_at <= self.created_before)
        return stmt


async def _validate_property(session: AsyncSession, property_id: uuid.UUID | None) -> None:
    if property_id is None:
        return
    if await session.get(Property, property_id) is None:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Property {property_id} does not exist",
        )


@router.get(
    "",
    response_model=Page[LeadRead],
    summary="List leads",
    description=(
        "Filterable, sortable and optionally paginated list of leads.\n\n"
        f"Sortable fields: `{'`, `'.join(sorted(SORTABLE))}`."
    ),
)
async def list_leads(
    filters: LeadFilters = Depends(),
    pagination: Pagination = Depends(),
    sorting: Sorting = Depends(),
    session: AsyncSession = Depends(get_session),
) -> dict:
    stmt = filters.apply(select(Lead))
    stmt = apply_sorting(stmt, sorting, SORTABLE, default_field="created_at")
    return await paginate(session, stmt, pagination)


@router.post(
    "",
    response_model=LeadRead,
    status_code=status.HTTP_201_CREATED,
    summary="Create a lead",
    description="Called by the chatbot as soon as it has captured a name and a phone number.",
)
async def create_lead(
    payload: LeadCreate,
    session: AsyncSession = Depends(get_session),
) -> Lead:
    await _validate_property(session, payload.interested_property_id)
    obj = Lead(**payload.model_dump())
    session.add(obj)
    await session.commit()
    await session.refresh(obj)
    return obj


@router.get("/{lead_id}", response_model=LeadRead)
async def get_lead(
    lead_id: uuid.UUID,
    session: AsyncSession = Depends(get_session),
) -> Lead:
    return await get_or_404(session, Lead, lead_id, "Lead")


@router.patch(
    "/{lead_id}",
    response_model=LeadRead,
    summary="Update a lead",
    description=(
        "Partial update. `notes` is overwritten, so read the lead first if you want to append "
        "to the existing notes."
    ),
)
async def update_lead(
    lead_id: uuid.UUID,
    payload: LeadUpdate,
    session: AsyncSession = Depends(get_session),
) -> Lead:
    obj = await get_or_404(session, Lead, lead_id, "Lead")
    data = payload.model_dump(exclude_unset=True)
    if "interested_property_id" in data:
        await _validate_property(session, data["interested_property_id"])
    for field, value in data.items():
        setattr(obj, field, value)
    await session.commit()
    await session.refresh(obj)
    return obj


@router.delete("/{lead_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_lead(
    lead_id: uuid.UUID,
    session: AsyncSession = Depends(get_session),
) -> Response:
    obj = await get_or_404(session, Lead, lead_id, "Lead")
    await session.delete(obj)
    await session.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
