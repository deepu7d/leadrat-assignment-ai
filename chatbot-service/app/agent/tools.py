"""Tools the agent can call.

`search_properties` is implemented as a worked example. The rest are YOUR job:
fill in each TODO using `crm` from app/crm_client.py, and keep returning small
JSON-ish dicts - whatever you return is fed back to Gemini as text, so trim it.

Tips
----
* Tool docstrings are the tool description the model sees. Be explicit about
  when to call it and what each argument means.
* Return errors as data (e.g. {"error": "..."}) instead of raising. `ToolNode`
  re-raises anything that is not a tool-argument error, which turns a CRM 409 or
  a timeout into a 500 for the whole `/chat` request.
* Whatever dict you return is JSON-encoded into the ToolMessage, so keep keys
  short and stable - `app/main.py` reads `lead_id` out of `create_lead`'s result.
"""
from typing import Any

from langchain_core.tools import tool

from app.crm_client import CRMError, crm


def _property_brief(row: dict) -> dict:
    """Keeps the payload small - the model does not need every column."""
    return {
        "property_id": row["id"],
        "name": row["name"],
        "location": row["location"],
        "price": float(row["price"]),
        "type": row["type"],
        "saleable_area_sqft": row["saleable_area_sqft"],
        "available_from": row["available_from"],
        "construction_status": row["construction_status"],
    }


@tool
async def search_properties(
    query: str | None = None,
    location: str | None = None,
    bhk: str | None = None,
    price_min: float | None = None,
    price_max: float | None = None,
    area_min: int | None = None,
    construction_status: str | None = None,
    limit: int = 3,
) -> dict:
    """Search the property inventory.

    Args:
        query: free text, matched against name, location and description.
        location: locality or city, e.g. "Whitefield" or "Pune".
        bhk: one of "1BHK", "2BHK", "3BHK".
        price_min: minimum price in INR.
        price_max: maximum price in INR.
        area_min: minimum saleable area in sqft.
        construction_status: "completed" for ready-to-move, or "under-construction".
        limit: how many properties to return (max 5).
    """
    try:
        page = await crm.search_properties(
            q=query,
            location=location,
            type=bhk,
            price_min=price_min,
            price_max=price_max,
            area_min=area_min,
            construction_status=construction_status,
            sort_by="price",
            sort_order="asc",
            page=1,
            page_size=min(max(limit, 1), 5),
        )
    except CRMError as exc:
        return {"error": str(exc)}

    return {
        "total_matches": page["total"],
        "properties": [_property_brief(row) for row in page["items"]],
    }


@tool
async def create_lead(
    name: str,
    phone_number: str,
    email: str | None = None,
    notes: str | None = None,
) -> dict:
    """Create the lead in the CRM. Call this once, as soon as you have the
    visitor's name and phone number. Returns the lead_id you must reuse later.

    Args:
        name: visitor's full name.
        phone_number: visitor's phone number as they typed it.
        email: optional email.
        notes: anything you already know about what they are looking for.
    """
    # TODO: call crm.create_lead(...) and return {"lead_id": ..., "name": ..., "status": ...}
    raise NotImplementedError("Implement create_lead")


@tool
async def save_lead_notes(lead_id: str, notes: str) -> dict:
    """Save/refresh what we know about this lead's requirements (budget, locality,
    BHK, timeline). Call it whenever the visitor reveals a new requirement.

    Args:
        lead_id: id returned by create_lead.
        notes: the new requirement in one short sentence.
    """
    # TODO: PATCH /leads/{id} overwrites `notes`, so read the lead first with
    # crm.get_lead(lead_id), append your line to the existing notes, then call
    # crm.update_lead(lead_id, notes=merged).
    raise NotImplementedError("Implement save_lead_notes")


@tool
async def set_interested_property(lead_id: str, property_id: str) -> dict:
    """Mark which property the lead is interested in.

    Args:
        lead_id: id returned by create_lead.
        property_id: property_id from search_properties.
    """
    # TODO: crm.update_lead(lead_id, interested_property_id=property_id)
    raise NotImplementedError("Implement set_interested_property")


@tool
async def find_available_brokers(date: str, slot_minutes: int = 60) -> dict:
    """List broker agents free for a slot, before booking a site visit.

    Args:
        date: slot start in ISO-8601 UTC, e.g. "2026-08-14T10:30:00Z".
        slot_minutes: slot length, default 60.
    """
    # TODO: crm.available_broker_agents(date=date, slot_minutes=slot_minutes)
    # Return only broker_id + name, and handle the empty list case.
    raise NotImplementedError("Implement find_available_brokers")


@tool
async def book_site_visit(
    lead_id: str,
    broker_id: str,
    date: str,
    property_id: str | None = None,
    notes: str | None = None,
) -> dict:
    """Book a site visit for the lead with a broker agent.

    Args:
        lead_id: id returned by create_lead.
        broker_id: id from find_available_brokers.
        date: slot start in ISO-8601 UTC.
        property_id: the property being visited, if known.
        notes: anything the broker should know.
    """
    # TODO: crm.create_site_visit(...). The CRM answers 409 if that broker is
    # already booked around that time - turn that into a friendly "slot taken,
    # want another time?" instead of an exception.
    raise NotImplementedError("Implement book_site_visit")


@tool
async def list_site_visits(lead_id: str) -> dict:
    """List this lead's site visits so the visitor can review or cancel one.

    Args:
        lead_id: id returned by create_lead.
    """
    # TODO: crm.list_site_visits(lead_id=lead_id, status="SCHEDULED", sort_by="date")
    raise NotImplementedError("Implement list_site_visits")


@tool
async def cancel_site_visit(visit_id: str) -> dict:
    """Cancel a scheduled site visit.

    Args:
        visit_id: id from list_site_visits.
    """
    # TODO: crm.cancel_site_visit(visit_id)
    raise NotImplementedError("Implement cancel_site_visit")


TOOLS: list[Any] = [
    search_properties,
    create_lead,
    save_lead_notes,
    set_interested_property,
    find_available_brokers,
    book_site_visit,
    list_site_visits,
    cancel_site_visit,
]
