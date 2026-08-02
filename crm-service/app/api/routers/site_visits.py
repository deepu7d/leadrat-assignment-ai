import uuid
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy import Select, select, or_
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import Pagination, Sorting, apply_sorting, as_utc, get_or_404, paginate
from app.core.config import settings
from app.db.session import get_session
from app.models.broker_agent import BrokerAgent
from app.models.enums import LeadStatus, SiteVisitStatus
from app.models.lead import Lead
from app.models.property import Property
from app.models.site_visit import SiteVisit
from app.schemas.common import Page
from app.schemas.site_visit import SiteVisitCreate, SiteVisitRead, SiteVisitUpdate

router = APIRouter(prefix="/site-visits", tags=["site-visits"])

SORTABLE = {
    "date": SiteVisit.date,
    "status": SiteVisit.status,
    "created_at": SiteVisit.created_at,
    "updated_at": SiteVisit.updated_at,
}


class SiteVisitFilters:
    def __init__(
        self,
        q: str | None = Query(None, description="Free text over lead name, phone, broker name, property name"),
        lead_id: uuid.UUID | None = Query(None),
        broker_id: uuid.UUID | None = Query(None),
        property_id: uuid.UUID | None = Query(None),
        status: list[SiteVisitStatus] | None = Query(None, description="Repeatable"),
        date_from: datetime | None = Query(None, description="date >= this timestamp"),
        date_to: datetime | None = Query(None, description="date <= this timestamp"),
    ) -> None:
        self.q = q
        self.lead_id = lead_id
        self.broker_id = broker_id
        self.property_id = property_id
        self.status = status
        self.date_from = date_from
        self.date_to = date_to

    def apply(self, stmt: Select) -> Select:
        if self.q:
            like = f"%{self.q}%"
            stmt = stmt.outerjoin(Lead, SiteVisit.lead_id == Lead.id) \
                       .outerjoin(BrokerAgent, SiteVisit.broker_id == BrokerAgent.id) \
                       .outerjoin(Property, SiteVisit.property_id == Property.id) \
                       .where(
                           or_(
                               Lead.name.ilike(like),
                               Lead.phone_number.ilike(like),
                               BrokerAgent.name.ilike(like),
                               Property.name.ilike(like),
                           )
                       )
        if self.lead_id:
            stmt = stmt.where(SiteVisit.lead_id == self.lead_id)
        if self.broker_id:
            stmt = stmt.where(SiteVisit.broker_id == self.broker_id)
        if self.property_id:
            stmt = stmt.where(SiteVisit.property_id == self.property_id)
        if self.status:
            stmt = stmt.where(SiteVisit.status.in_(self.status))
        if self.date_from:
            stmt = stmt.where(SiteVisit.date >= as_utc(self.date_from))
        if self.date_to:
            stmt = stmt.where(SiteVisit.date <= as_utc(self.date_to))
        return stmt


async def _assert_refs_exist(
    session: AsyncSession,
    lead_id: uuid.UUID | None,
    broker_id: uuid.UUID | None,
    property_id: uuid.UUID | None,
) -> None:
    if lead_id is not None and await session.get(Lead, lead_id) is None:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Lead {lead_id} does not exist",
        )
    if broker_id is not None and await session.get(BrokerAgent, broker_id) is None:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Broker agent {broker_id} does not exist",
        )
    if property_id is not None and await session.get(Property, property_id) is None:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Property {property_id} does not exist",
        )


async def _assert_broker_free(
    session: AsyncSession,
    broker_id: uuid.UUID,
    slot_start: datetime,
    exclude_visit_id: uuid.UUID | None = None,
) -> None:
    """409 if the broker already has a SCHEDULED visit inside the same slot window."""
    window = timedelta(minutes=settings.default_slot_minutes)
    stmt = select(SiteVisit).where(
        SiteVisit.broker_id == broker_id,
        SiteVisit.status == SiteVisitStatus.SCHEDULED,
        SiteVisit.date > slot_start - window,
        SiteVisit.date < slot_start + window,
    )
    if exclude_visit_id:
        stmt = stmt.where(SiteVisit.id != exclude_visit_id)
    clash = (await session.execute(stmt)).scalars().first()
    if clash is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=(
                f"Broker agent {broker_id} already has a site visit at "
                f"{clash.date.isoformat()}. Pick another slot or another broker "
                f"(see GET /broker-agents/available)."
            ),
        )


async def _sync_lead_status(session: AsyncSession, lead_id: uuid.UUID, new: LeadStatus) -> None:
    lead = await session.get(Lead, lead_id)
    if lead is not None:
        lead.status = new


@router.get(
    "",
    response_model=Page[SiteVisitRead],
    summary="List site visits",
    description=(
        "Filterable, sortable and optionally paginated list of site visits. Each row embeds a "
        "lead summary, the broker and the property.\n\n"
        f"Sortable fields: `{'`, `'.join(sorted(SORTABLE))}`."
    ),
)
async def list_site_visits(
    filters: SiteVisitFilters = Depends(),
    pagination: Pagination = Depends(),
    sorting: Sorting = Depends(),
    session: AsyncSession = Depends(get_session),
) -> dict:
    stmt = filters.apply(select(SiteVisit))
    stmt = apply_sorting(stmt, sorting, SORTABLE, default_field="date")
    return await paginate(session, stmt, pagination)


@router.post(
    "",
    response_model=SiteVisitRead,
    status_code=status.HTTP_201_CREATED,
    summary="Schedule a site visit",
    description=(
        "Validates that the lead / broker / property exist and that the broker has no other "
        "SCHEDULED visit in the same slot window "
        f"(+/- {settings.default_slot_minutes} minutes). Returns 409 on a clash.\n\n"
        "Side effect: the lead's status is moved to CONTACTED if it is still NEW."
    ),
)
async def create_site_visit(
    payload: SiteVisitCreate,
    session: AsyncSession = Depends(get_session),
) -> SiteVisit:
    await _assert_refs_exist(session, payload.lead_id, payload.broker_id, payload.property_id)
    slot_start = as_utc(payload.date)
    await _assert_broker_free(session, payload.broker_id, slot_start)

    obj = SiteVisit(**{**payload.model_dump(), "date": slot_start})
    session.add(obj)

    lead = await session.get(Lead, payload.lead_id)
    if lead is not None and lead.status in (LeadStatus.NEW, LeadStatus.SITE_VISIT_CANCELLED):
        lead.status = LeadStatus.CONTACTED

    await session.commit()
    await session.refresh(obj)
    return obj


@router.get("/{visit_id}", response_model=SiteVisitRead)
async def get_site_visit(
    visit_id: uuid.UUID,
    session: AsyncSession = Depends(get_session),
) -> SiteVisit:
    return await get_or_404(session, SiteVisit, visit_id, "Site visit")


@router.patch(
    "/{visit_id}",
    response_model=SiteVisitRead,
    summary="Update / reschedule a site visit",
    description="Rescheduling re-runs the broker clash check. Returns 409 on a clash.",
)
async def update_site_visit(
    visit_id: uuid.UUID,
    payload: SiteVisitUpdate,
    session: AsyncSession = Depends(get_session),
) -> SiteVisit:
    obj = await get_or_404(session, SiteVisit, visit_id, "Site visit")
    data = payload.model_dump(exclude_unset=True)

    await _assert_refs_exist(
        session, data.get("lead_id"), data.get("broker_id"), data.get("property_id")
    )
    if "date" in data and data["date"] is not None:
        data["date"] = as_utc(data["date"])

    new_status = data.get("status", obj.status)
    new_broker = data.get("broker_id", obj.broker_id)
    new_date = data.get("date", obj.date)
    if new_status == SiteVisitStatus.SCHEDULED and (
        new_broker != obj.broker_id or new_date != obj.date
    ):
        await _assert_broker_free(session, new_broker, new_date, exclude_visit_id=obj.id)

    for field, value in data.items():
        setattr(obj, field, value)

    if data.get("status") == SiteVisitStatus.CANCELLED:
        await _sync_lead_status(session, obj.lead_id, LeadStatus.SITE_VISIT_CANCELLED)
    elif data.get("status") == SiteVisitStatus.COMPLETED:
        await _sync_lead_status(session, obj.lead_id, LeadStatus.SITE_VISIT_DONE)
    elif data.get("status") == SiteVisitStatus.SCHEDULED:
        lead = await session.get(Lead, obj.lead_id)
        if lead and lead.status == LeadStatus.SITE_VISIT_CANCELLED:
            lead.status = LeadStatus.CONTACTED

    await session.commit()
    await session.refresh(obj)
    return obj


@router.post(
    "/{visit_id}/cancel",
    response_model=SiteVisitRead,
    summary="Cancel a site visit",
    description=(
        "Soft cancel: sets the visit status to CANCELLED (the row is kept for history) and moves "
        "the lead to SITE_VISIT_CANCELLED."
    ),
)
async def cancel_site_visit(
    visit_id: uuid.UUID,
    session: AsyncSession = Depends(get_session),
) -> SiteVisit:
    obj = await get_or_404(session, SiteVisit, visit_id, "Site visit")
    if obj.status == SiteVisitStatus.COMPLETED:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A completed site visit cannot be cancelled",
        )
    obj.status = SiteVisitStatus.CANCELLED
    await _sync_lead_status(session, obj.lead_id, LeadStatus.SITE_VISIT_CANCELLED)
    await session.commit()
    await session.refresh(obj)
    return obj


@router.post(
    "/{visit_id}/complete",
    response_model=SiteVisitRead,
    summary="Mark a site visit as done",
    description="Sets the visit status to COMPLETED and moves the lead to SITE_VISIT_DONE.",
)
async def complete_site_visit(
    visit_id: uuid.UUID,
    session: AsyncSession = Depends(get_session),
) -> SiteVisit:
    obj = await get_or_404(session, SiteVisit, visit_id, "Site visit")
    if obj.status == SiteVisitStatus.CANCELLED:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A cancelled site visit cannot be completed",
        )
    obj.status = SiteVisitStatus.COMPLETED
    await _sync_lead_status(session, obj.lead_id, LeadStatus.SITE_VISIT_DONE)
    await session.commit()
    await session.refresh(obj)
    return obj


@router.delete(
    "/{visit_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Hard delete a site visit",
    description="Prefer POST /site-visits/{visit_id}/cancel so the history is kept.",
)
async def delete_site_visit(
    visit_id: uuid.UUID,
    session: AsyncSession = Depends(get_session),
) -> Response:
    obj = await get_or_404(session, SiteVisit, visit_id, "Site visit")
    await session.delete(obj)
    await session.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
