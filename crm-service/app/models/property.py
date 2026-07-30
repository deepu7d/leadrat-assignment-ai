from datetime import date

from sqlalchemy import Date, Enum, Index, Integer, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin
from app.models.enums import ConstructionStatus, PropertyType, enum_values


class Property(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "properties"

    name: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    location: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    price: Mapped[float] = mapped_column(Numeric(14, 2), nullable=False, index=True)
    type: Mapped[PropertyType] = mapped_column(
        Enum(
            PropertyType,
            name="property_type",
            values_callable=enum_values,
            native_enum=True,
        ),
        nullable=False,
        index=True,
    )
    saleable_area_sqft: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    available_from: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    description: Mapped[str] = mapped_column(Text, nullable=False, default="")
    construction_status: Mapped[ConstructionStatus] = mapped_column(
        Enum(
            ConstructionStatus,
            name="construction_status",
            values_callable=enum_values,
            native_enum=True,
        ),
        nullable=False,
        index=True,
    )

    __table_args__ = (Index("ix_properties_location_type", "location", "type"),)
