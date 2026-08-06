"""Integration tests for household members (User Story 3)."""

from __future__ import annotations

import httpx
import pytest

from home.config import Settings
from home.db import db
from home.household import service


@pytest.mark.asyncio
async def test_member_add_edit_archive(
    auth_client: httpx.AsyncClient, settings: Settings
) -> None:
    """A member can be added, edited, and archived while remaining retained."""
    token = auth_client.cookies["home_csrf"]
    created = await auth_client.post(
        "/members", data={"_csrf": token, "name": "Kari", "relation": "ektefelle"}
    )
    assert created.status_code == 303
    listing = await auth_client.get("/members")
    assert "Kari" in listing.text

    async with db(settings) as conn:
        members = await service.list_members(conn)
    kari = next(row for row in members if row["name"] == "Kari")

    updated = await auth_client.post(
        f"/members/{kari['id']}", data={"_csrf": token, "name": "Kari Nordmann"}
    )
    assert updated.status_code == 303
    assert "Kari Nordmann" in (await auth_client.get("/members")).text

    archived = await auth_client.post(
        f"/members/{kari['id']}/archive", data={"_csrf": token}
    )
    assert archived.status_code == 303
    async with db(settings) as conn:
        active = await service.list_members(conn)
        everything = await service.list_members(conn, include_archived=True)
    assert all(row["id"] != kari["id"] for row in active)
    stored = next(row for row in everything if row["id"] == kari["id"])
    assert stored["archived_at"] is not None


@pytest.mark.asyncio
async def test_member_requires_name(auth_client: httpx.AsyncClient) -> None:
    """Creating a member without a name is rejected."""
    token = auth_client.cookies["home_csrf"]
    response = await auth_client.post("/members", data={"_csrf": token, "name": "  "})
    assert response.status_code == 400
