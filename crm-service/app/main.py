from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routers import broker_agents, health, leads, properties, site_visits
from app.core.config import settings

DESCRIPTION = """
CRM service for the real-estate lead-capture assignment.

**Resources**

* `properties` - inventory the chatbot searches through (seeded with 100 rows)
* `leads` - people captured by the chatbot (name + phone_number are mandatory)
* `broker-agents` - agents who take site visits (seeded with 10 rows)
* `site-visits` - a lead meeting a broker at a point in time

**List endpoint conventions**

Every list endpoint supports filters (see each endpoint's parameters), sorting
(`sort_by`, `sort_order`) and pagination (`page`, `page_size`, or `paginate=false`
to get everything). Responses are wrapped as
`{ items, total, page, page_size, pages }`.

All timestamps are ISO-8601. Naive timestamps are interpreted as UTC.
No authentication - this service is meant to run locally.
"""

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description=DESCRIPTION,
    openapi_tags=[
        {"name": "properties", "description": "Property inventory CRUD."},
        {"name": "leads", "description": "Leads captured by the chatbot."},
        {"name": "broker-agents", "description": "Broker agents and their availability."},
        {"name": "site-visits", "description": "Scheduling, rescheduling and cancelling visits."},
        {"name": "meta", "description": "Service info and health."},
    ],
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(properties.router)
app.include_router(leads.router)
app.include_router(broker_agents.router)
app.include_router(site_visits.router)
