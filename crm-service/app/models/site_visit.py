import uuid
from datetime import datetime

from sqlalchemy import DateTime, Enum, ForeignKey, Index, Text
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin
from app.models.enums import SiteVisitStatus, enum_values


class SiteVisit(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "site_visits"

    lead_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("leads.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    broker_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("broker_agents.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    property_id: Mapped[uuid.UUID | None] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("properties.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True)
    status: Mapped[SiteVisitStatus] = mapped_column(
        Enum(
            SiteVisitStatus,
            name="site_visit_status",
            values_callable=enum_values,
            native_enum=True,
        ),
        nullable=False,
        default=SiteVisitStatus.SCHEDULED,
        server_default=SiteVisitStatus.SCHEDULED.value,
        index=True,
    )
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    lead: Mapped["Lead"] = relationship(back_populates="site_visits", lazy="selectin")  # noqa: F821
    broker: Mapped["BrokerAgent"] = relationship(  # noqa: F821
        back_populates="site_visits", lazy="selectin"
    )
    property: Mapped["Property | None"] = relationship(lazy="selectin")  # noqa: F821

    __table_args__ = (Index("ix_site_visits_broker_date", "broker_id", "date"),)
