"""Thin async HTTP client for the CRM service.

This file is COMPLETE - you should not need to change it. Call it from your tools
in `app/agent/tools.py`.
"""
from typing import Any

import httpx

from app.config import settings


class CRMError(RuntimeError):
    """Raised when the CRM service answers with an error status."""


class CRMClient:
    def __init__(self, base_url: str | None = None, timeout: float | None = None) -> None:
        self.base_url = (base_url or settings.crm_base_url).rstrip("/")
        self.timeout = timeout or settings.crm_timeout_seconds

    async def _request(self, method: str, path: str, **kwargs: Any) -> Any:
        async with httpx.AsyncClient(base_url=self.base_url, timeout=self.timeout) as client:
            response = await client.request(method, path, **kwargs)
        if response.status_code >= 400:
            raise CRMError(f"{method} {path} -> {response.status_code}: {response.text[:400]}")
        if response.status_code == 204 or not response.content:
            return None
        return response.json()

    # ---------------------------------------------------------------- properties

    async def search_properties(self, **params: Any) -> dict:
        """GET /properties. Useful params: q, location, type, price_min, price_max,
        area_min, area_max, construction_status, available_from_before, sort_by,
        sort_order, page, page_size."""
        return await self._request("GET", "/properties", params=_clean(params))

    async def get_property(self, property_id: str) -> dict:
        return await self._request("GET", f"/properties/{property_id}")

    # --------------------------------------------------------------------- leads

    async def create_lead(self, **payload: Any) -> dict:
        """POST /leads. Requires name and phone_number."""
        return await self._request("POST", "/leads", json=_clean(payload))

    async def get_lead(self, lead_id: str) -> dict:
        return await self._request("GET", f"/leads/{lead_id}")

    async def list_leads(self, **params: Any) -> dict:
        return await self._request("GET", "/leads", params=_clean(params))

    async def update_lead(self, lead_id: str, **payload: Any) -> dict:
        """PATCH /leads/{id}. `notes` is overwritten, so read the lead first if appending."""
        return await self._request("PATCH", f"/leads/{lead_id}", json=_clean(payload))

    # ------------------------------------------------------------- broker agents

    async def list_broker_agents(self, **params: Any) -> dict:
        return await self._request("GET", "/broker-agents", params=_clean(params))

    async def available_broker_agents(self, date: str, slot_minutes: int = 60) -> list[dict]:
        """GET /broker-agents/available?date=...&slot_minutes=..."""
        return await self._request(
            "GET", "/broker-agents/available", params={"date": date, "slot_minutes": slot_minutes}
        )

    # --------------------------------------------------------------- site visits

    async def create_site_visit(self, **payload: Any) -> dict:
        """POST /site-visits. Requires lead_id, broker_id, date. 409 if the broker is busy."""
        return await self._request("POST", "/site-visits", json=_clean(payload))

    async def list_site_visits(self, **params: Any) -> dict:
        return await self._request("GET", "/site-visits", params=_clean(params))

    async def cancel_site_visit(self, visit_id: str) -> dict:
        return await self._request("POST", f"/site-visits/{visit_id}/cancel")

    async def reschedule_site_visit(self, visit_id: str, **payload: Any) -> dict:
        return await self._request("PATCH", f"/site-visits/{visit_id}", json=_clean(payload))


def _clean(data: dict) -> dict:
    """Drops None values so we never send `?price_min=None`."""
    return {key: value for key, value in data.items() if value is not None}


crm = CRMClient()
