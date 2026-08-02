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
        query: short, specific keywords only (e.g. "clubhouse" or "Godrej"). NEVER put the user's full sentence here. Leave empty unless searching for a specific feature or builder name.
        location: locality or city, e.g. "Whitefield" or "Pune".
        bhk: one of "1BHK", "2BHK", "3BHK".
        price_min: minimum price in LAKHS (e.g., for 2 Crores pass 200). Leave empty if the user only says 'under X'.
        price_max: maximum price in LAKHS (e.g., for 2 Crores pass 200). Leave empty if the user only says 'above X'.
        area_min: minimum saleable area in sqft.
        construction_status: "completed" for ready-to-move, or "under-construction".
        limit: how many properties to return (max 5).
    """
    if bhk:
        bhk = bhk.upper().replace(" ", "")

    if price_min is not None:
        price_min = price_min * 100000

    if price_max is not None:
        price_max = price_max * 100000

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
    """Create the lead in the CRM, or return the existing lead if the phone number is already registered. Call this once, as soon as you have the
    visitor's name and phone number. Returns the lead_id you must reuse later.

    Args:
        name: visitor's full name.
        phone_number: visitor's phone number as they typed it.
        email: optional email.
        notes: anything you already know about what they are looking for.
    """
    try:
        # Check if lead already exists
        existing_leads_page = await crm.list_leads(phone_number=phone_number)
        if existing_leads_page and existing_leads_page.get("items"):
            for lead in existing_leads_page["items"]:
                # The CRM returns partial matches for phone numbers, so we check for exact match
                if lead["phone_number"] == phone_number:
                    # Append new notes if provided
                    final_notes = lead.get("notes") or ""
                    if notes:
                        final_notes = f"{final_notes}\n{notes}".strip()
                        await crm.update_lead(lead["id"], notes=final_notes)
                    
                    result = {
                        "lead_id": lead["id"],
                        "name": lead["name"],
                        "status": "existing_lead",
                        "past_notes": final_notes,
                    }
                    if lead.get("interested_property"):
                        result["interested_property_name"] = lead["interested_property"].get("name")
                    
                    try:
                        visits_page = await crm.list_site_visits(lead_id=lead["id"], status="SCHEDULED", sort_by="date", sort_order="asc")
                        if visits_page and visits_page.get("items"):
                            visits_brief = []
                            for v in visits_page["items"]:
                                v_brief = {"date": v["date"]}
                                if "property" in v and v["property"]:
                                    v_brief["property_name"] = v["property"]["name"]
                                if "broker" in v and v["broker"]:
                                    v_brief["broker_name"] = v["broker"]["name"]
                                visits_brief.append(v_brief)
                            result["upcoming_site_visits"] = visits_brief
                    except CRMError:
                        pass
                    
                    return result

        lead = await crm.create_lead(
            name=name,
            phone_number=phone_number,
            email=email,
            notes=notes,
        )
        return {"lead_id": lead["id"], "name": lead["name"], "status": lead["status"]}
    except CRMError as exc:
        return {"error": str(exc)}


@tool
async def save_lead_notes(lead_id: str, notes: str) -> dict:
    """Save/refresh what we know about this lead's requirements (budget, locality,
    BHK, timeline). Call it whenever the visitor reveals a new requirement.

    Args:
        lead_id: id returned by create_lead.
        notes: the new requirement in one short sentence.
    """
    try:
        lead = await crm.get_lead(lead_id)
        current_notes = lead.get("notes") or ""
        merged_notes = f"{current_notes}\n{notes}".strip()
        updated = await crm.update_lead(lead_id, notes=merged_notes)
        return {"lead_id": updated["id"], "status": "notes_saved"}
    except CRMError as exc:
        return {"error": str(exc)}


@tool
async def set_interested_property(lead_id: str, property_id: str) -> dict:
    """Mark which property the lead is interested in.

    Args:
        lead_id: id returned by create_lead.
        property_id: property_id from search_properties.
    """
    try:
        updated = await crm.update_lead(lead_id, interested_property_id=property_id)
        return {"lead_id": updated["id"], "status": "property_set"}
    except CRMError as exc:
        return {"error": str(exc)}


@tool
async def find_available_brokers(date: str, slot_minutes: int = 60) -> dict:
    """List broker agents free for a slot, before booking a site visit.

    Args:
        date: slot start in ISO-8601 UTC, e.g. "2026-08-14T10:30:00Z".
        slot_minutes: slot length, default 60.
    """
    try:
        brokers = await crm.available_broker_agents(date=date, slot_minutes=slot_minutes)
        if not brokers:
            return {"message": "No brokers available at this time."}
        return {"brokers": [{"broker_id": b["id"], "name": b["name"]} for b in brokers]}
    except CRMError as exc:
        return {"error": str(exc)}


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
    try:
        visit = await crm.create_site_visit(
            lead_id=lead_id,
            broker_id=broker_id,
            date=date,
            property_id=property_id,
            notes=notes,
        )
        return {"visit_id": visit["id"], "status": "booked", "date": visit["date"]}
    except CRMError as exc:
        if "409" in str(exc):
            return {"error": "Broker is already booked at that time. Would you like another time?"}
        return {"error": str(exc)}


@tool
async def list_site_visits(lead_id: str) -> dict:
    """List this lead's site visits so the visitor can review or cancel one.

    Args:
        lead_id: id returned by create_lead.
    """
    try:
        page = await crm.list_site_visits(lead_id=lead_id, status="SCHEDULED", sort_by="date", sort_order="asc")
        visits = []
        for v in page.get("items", []):
            visit_info = {
                "visit_id": v["id"],
                "date": v["date"],
                "status": v["status"],
            }
            if "property" in v and v["property"]:
                visit_info["property_name"] = v["property"]["name"]
            if "broker" in v and v["broker"]:
                visit_info["broker_name"] = v["broker"]["name"]
            visits.append(visit_info)
        return {"visits": visits}
    except CRMError as exc:
        return {"error": str(exc)}


@tool
async def cancel_site_visit(visit_id: str) -> dict:
    """Cancel a scheduled site visit.

    Args:
        visit_id: id from list_site_visits.
    """
    try:
        await crm.cancel_site_visit(visit_id)
        return {"visit_id": visit_id, "status": "cancelled"}
    except CRMError as exc:
        return {"error": str(exc)}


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
