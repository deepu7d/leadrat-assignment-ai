import uuid
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy import Select, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import Pagination, Sorting, apply_sorting, as_utc, get_or_404, paginate
from app.core.config import settings
from app.db.session import get_session
from app.models.broker_agent import BrokerAgent
from app.models.enums import SiteVisitStatus
from app.models.site_visit import SiteVisit
from app.schemas.broker_agent import BrokerAgentCreate, BrokerAgentRead, BrokerAgentUpdate
from app.schemas.common import Page

router = APIRouter(prefix="/broker-agents", tags=["broker-agents"])

SORTABLE = {
    "name": BrokerAgent.name,
    "phone_number": BrokerAgent.phone_number,
    "email": BrokerAgent.email,
    "created_at": BrokerAgent.created_at,
    "updated_at": BrokerAgent.updated_at,
}


class BrokerAgentFilters:
    def __init__(
        self,
        q: str | None = Query(None, description="Free text over name, phone_number, email"),
        name: str | None = Query(None, description="Case-insensitive contains"),
        phone_number: str | None = Query(None, description="Case-insensitive contains"),
        email: str | None = Query(None, description="Case-insensitive contains"),
    ) -> None:
        self.q = q
        self.name = name
        self.phone_number = phone_number
        self.email = email

    def apply(self, stmt: Select) -> Select:
        if self.q:
            like = f"%{self.q}%"
            stmt = stmt.where(
                or_(
                    BrokerAgent.name.ilike(like),
                    BrokerAgent.phone_number.ilike(like),
                    BrokerAgent.email.ilike(like),
                )
            )
        if self.name:
            stmt = stmt.where(BrokerAgent.name.ilike(f"%{self.name}%"))
        if self.phone_number:
            stmt = stmt.where(BrokerAgent.phone_number.ilike(f"%{self.phone_number}%"))
        if self.email:
            stmt = stmt.where(BrokerAgent.email.ilike(f"%{self.email}%"))
        return stmt


@router.get(
    "",
    response_model=Page[BrokerAgentRead],
    summary="List broker agents",
    description=(
        "Filterable, sortable and optionally paginated list of broker agents.\n\n"
        f"Sortable fields: `{'`, `'.join(sorted(SORTABLE))}`."
    ),
)
async def list_broker_agents(
    filters: BrokerAgentFilters = Depends(),
    pagination: Pagination = Depends(),
    sorting: Sorting = Depends(),
    session: AsyncSession = Depends(get_session),
) -> dict:
    stmt = filters.apply(select(BrokerAgent))
    stmt = apply_sorting(stmt, sorting, SORTABLE, default_field="name")
    return await paginate(session, stmt, pagination)


# NOTE: declared before /{broker_id} so the literal path wins the match.
@router.get(
    "/available",
    response_model=list[BrokerAgentRead],
    summary="Broker agents free for a slot",
    description=(
        "Returns the broker agents that have no SCHEDULED site visit overlapping the window "
        "`[date, date + slot_minutes)`. Use this before creating a site visit."
    ),
)
async def available_broker_agents(
    date: datetime = Query(description="Slot start, ISO-8601. Naive values are treated as UTC."),
    slot_minutes: int = Query(
        settings.default_slot_minutes, ge=15, le=480, description="Slot length in minutes"
    ),
    session: AsyncSession = Depends(get_session),
) -> list[BrokerAgent]:
    slot_start = as_utc(date)
    slot_end = slot_start + timedelta(minutes=slot_minutes)

    busy = select(SiteVisit.broker_id).where(
        SiteVisit.status == SiteVisitStatus.SCHEDULED,
        SiteVisit.date < slot_end,
        SiteVisit.date > slot_start - timedelta(minutes=slot_minutes),
    )
    stmt = (
        select(BrokerAgent)
        .where(BrokerAgent.id.not_in(busy))
        .order_by(BrokerAgent.name.asc())
    )
    return list((await session.execute(stmt)).scalars().all())


@router.post("", response_model=BrokerAgentRead, status_code=status.HTTP_201_CREATED)
async def create_broker_agent(
    payload: BrokerAgentCreate,
    session: AsyncSession = Depends(get_session),
) -> BrokerAgent:
    obj = BrokerAgent(**payload.model_dump())
    session.add(obj)
    try:
        await session.commit()
    except IntegrityError:
        await session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A broker agent with this phone_number or email already exists",
        )
    await session.refresh(obj)
    return obj


@router.get("/{broker_id}", response_model=BrokerAgentRead)
async def get_broker_agent(
    broker_id: uuid.UUID,
    session: AsyncSession = Depends(get_session),
) -> BrokerAgent:
    return await get_or_404(session, BrokerAgent, broker_id, "Broker agent")


@router.patch("/{broker_id}", response_model=BrokerAgentRead)
async def update_broker_agent(
    broker_id: uuid.UUID,
    payload: BrokerAgentUpdate,
    session: AsyncSession = Depends(get_session),
) -> BrokerAgent:
    obj = await get_or_404(session, BrokerAgent, broker_id, "Broker agent")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(obj, field, value)
    try:
        await session.commit()
    except IntegrityError:
        await session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A broker agent with this phone_number or email already exists",
        )
    await session.refresh(obj)
    return obj


@router.delete("/{broker_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_broker_agent(
    broker_id: uuid.UUID,
    session: AsyncSession = Depends(get_session),
) -> Response:
    obj = await get_or_404(session, BrokerAgent, broker_id, "Broker agent")
    await session.delete(obj)
    await session.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
