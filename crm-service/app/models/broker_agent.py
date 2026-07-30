from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class BrokerAgent(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "broker_agents"

    name: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    phone_number: Mapped[str] = mapped_column(String(20), nullable=False, unique=True)
    email: Mapped[str] = mapped_column(String(200), nullable=False, unique=True)

    site_visits: Mapped[list["SiteVisit"]] = relationship(  # noqa: F821
        back_populates="broker", cascade="all, delete-orphan", passive_deletes=True
    )
