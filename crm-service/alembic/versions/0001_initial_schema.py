"""initial schema: properties, leads, broker_agents, site_visits

Revision ID: 0001
Revises:
Create Date: 2026-07-30

"""
import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None

property_type = postgresql.ENUM("1BHK", "2BHK", "3BHK", name="property_type", create_type=False)
construction_status = postgresql.ENUM(
    "under-construction", "completed", name="construction_status", create_type=False
)
lead_status = postgresql.ENUM(
    "NEW",
    "CONTACTED",
    "SITE_VISIT_DONE",
    "SITE_VISIT_CANCELLED",
    "DROPPED",
    name="lead_status",
    create_type=False,
)
site_visit_status = postgresql.ENUM(
    "SCHEDULED", "COMPLETED", "CANCELLED", name="site_visit_status", create_type=False
)


def upgrade() -> None:
    bind = op.get_bind()
    for enum_type in (property_type, construction_status, lead_status, site_visit_status):
        enum_type.create(bind, checkfirst=True)

    op.create_table(
        "properties",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            server_default=sa.text("gen_random_uuid()"),
            nullable=False,
        ),
        sa.Column("name", sa.String(length=200), nullable=False),
        sa.Column("location", sa.String(length=200), nullable=False),
        sa.Column("price", sa.Numeric(precision=14, scale=2), nullable=False),
        sa.Column("type", property_type, nullable=False),
        sa.Column("saleable_area_sqft", sa.Integer(), nullable=False),
        sa.Column("available_from", sa.Date(), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("construction_status", construction_status, nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_properties_name", "properties", ["name"])
    op.create_index("ix_properties_location", "properties", ["location"])
    op.create_index("ix_properties_price", "properties", ["price"])
    op.create_index("ix_properties_type", "properties", ["type"])
    op.create_index("ix_properties_saleable_area_sqft", "properties", ["saleable_area_sqft"])
    op.create_index("ix_properties_available_from", "properties", ["available_from"])
    op.create_index("ix_properties_construction_status", "properties", ["construction_status"])
    op.create_index("ix_properties_location_type", "properties", ["location", "type"])

    op.create_table(
        "broker_agents",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            server_default=sa.text("gen_random_uuid()"),
            nullable=False,
        ),
        sa.Column("name", sa.String(length=200), nullable=False),
        sa.Column("phone_number", sa.String(length=20), nullable=False),
        sa.Column("email", sa.String(length=200), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("phone_number"),
        sa.UniqueConstraint("email"),
    )
    op.create_index("ix_broker_agents_name", "broker_agents", ["name"])

    op.create_table(
        "leads",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            server_default=sa.text("gen_random_uuid()"),
            nullable=False,
        ),
        sa.Column("name", sa.String(length=200), nullable=False),
        sa.Column("phone_number", sa.String(length=20), nullable=False),
        sa.Column("email", sa.String(length=200), nullable=True),
        sa.Column("interested_property_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("status", lead_status, server_default="NEW", nullable=False),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.ForeignKeyConstraint(
            ["interested_property_id"], ["properties.id"], ondelete="SET NULL"
        ),
    )
    op.create_index("ix_leads_name", "leads", ["name"])
    op.create_index("ix_leads_phone_number", "leads", ["phone_number"])
    op.create_index("ix_leads_status", "leads", ["status"])
    op.create_index("ix_leads_interested_property_id", "leads", ["interested_property_id"])

    op.create_table(
        "site_visits",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            server_default=sa.text("gen_random_uuid()"),
            nullable=False,
        ),
        sa.Column("lead_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("broker_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("property_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("date", sa.DateTime(timezone=True), nullable=False),
        sa.Column("status", site_visit_status, server_default="SCHEDULED", nullable=False),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.ForeignKeyConstraint(["lead_id"], ["leads.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["broker_id"], ["broker_agents.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["property_id"], ["properties.id"], ondelete="SET NULL"),
    )
    op.create_index("ix_site_visits_lead_id", "site_visits", ["lead_id"])
    op.create_index("ix_site_visits_broker_id", "site_visits", ["broker_id"])
    op.create_index("ix_site_visits_property_id", "site_visits", ["property_id"])
    op.create_index("ix_site_visits_date", "site_visits", ["date"])
    op.create_index("ix_site_visits_status", "site_visits", ["status"])
    op.create_index("ix_site_visits_broker_date", "site_visits", ["broker_id", "date"])


def downgrade() -> None:
    op.drop_table("site_visits")
    op.drop_table("leads")
    op.drop_table("broker_agents")
    op.drop_table("properties")
    bind = op.get_bind()
    for enum_type in (site_visit_status, lead_status, construction_status, property_type):
        enum_type.drop(bind, checkfirst=True)
