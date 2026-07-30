import enum


class PropertyType(str, enum.Enum):
    ONE_BHK = "1BHK"
    TWO_BHK = "2BHK"
    THREE_BHK = "3BHK"


class ConstructionStatus(str, enum.Enum):
    UNDER_CONSTRUCTION = "under-construction"
    COMPLETED = "completed"


class LeadStatus(str, enum.Enum):
    NEW = "NEW"
    CONTACTED = "CONTACTED"
    SITE_VISIT_DONE = "SITE_VISIT_DONE"
    SITE_VISIT_CANCELLED = "SITE_VISIT_CANCELLED"
    DROPPED = "DROPPED"


class SiteVisitStatus(str, enum.Enum):
    SCHEDULED = "SCHEDULED"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"


def enum_values(enum_cls: type[enum.Enum]) -> list[str]:
    """Used by SQLAlchemy so the DB stores the enum *values*, not the member names."""
    return [member.value for member in enum_cls]
