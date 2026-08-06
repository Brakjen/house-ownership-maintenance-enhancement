"""Integration tests for the property profile and areas (User Stories 2 and 4)."""

from __future__ import annotations

import httpx
import pytest

from home.config import Settings
from home.db import db
from home.property import areas_service


@pytest.mark.asyncio
async def test_profile_create_and_persist(auth_client: httpx.AsyncClient) -> None:
    """A minimal profile is saved and its values persist on reload."""
    token = auth_client.cookies["home_csrf"]
    saved = await auth_client.post(
        "/property",
        data={"_csrf": token, "address": "Fjellvegen 1", "construction_year": "1998"},
    )
    assert saved.status_code == 200
    reloaded = await auth_client.get("/property")
    assert "Fjellvegen 1" in reloaded.text
    assert "1998" in reloaded.text


@pytest.mark.asyncio
async def test_areas_seeded_after_setup(
    auth_client: httpx.AsyncClient, settings: Settings
) -> None:
    """First-run setup seeds the default areas."""
    listing = await auth_client.get("/areas")
    assert listing.status_code == 200
    assert "Kjøkken" in listing.text
    async with db(settings) as conn:
        rows = await areas_service.list_areas(conn)
    assert len(rows) == len(areas_service.DEFAULT_AREAS)


@pytest.mark.asyncio
async def test_area_create_and_archive(
    auth_client: httpx.AsyncClient, settings: Settings
) -> None:
    """A custom area can be added and then archived (retained, not deleted)."""
    token = auth_client.cookies["home_csrf"]
    created = await auth_client.post("/areas", data={"_csrf": token, "name": "Loft"})
    assert created.status_code == 303

    async with db(settings) as conn:
        rows = await areas_service.list_areas(conn, include_archived=True)
    loft = next(row for row in rows if row["name"] == "Loft")

    archived = await auth_client.post(
        f"/areas/{loft['id']}/archive", data={"_csrf": token}
    )
    assert archived.status_code == 303
    async with db(settings) as conn:
        active = await areas_service.list_areas(conn)
        everything = await areas_service.list_areas(conn, include_archived=True)
    assert all(row["name"] != "Loft" for row in active)
    stored = next(row for row in everything if row["id"] == loft["id"])
    assert stored["archived_at"] is not None
