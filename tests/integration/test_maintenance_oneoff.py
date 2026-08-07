"""Integration tests for one-off maintenance items (User Story 1)."""

from __future__ import annotations

import httpx
import pytest

from home.config import Settings
from home.db import db
from home.maintenance import service as maint


@pytest.mark.asyncio
async def test_create_oneoff_unscheduled_then_planned(
    auth_client: httpx.AsyncClient, settings: Settings
) -> None:
    """A one-off item is unscheduled without a date and planned once dated."""
    token = auth_client.cookies["home_csrf"]
    created = await auth_client.post(
        "/maintenance", data={"_csrf": token, "title": "Bytt filter"}
    )
    assert created.status_code == 303
    async with db(settings) as conn:
        work = await maint.list_work(conn)
    item = next(w for w in work if w["title"] == "Bytt filter")
    assert item["status"] == "unscheduled"

    updated = await auth_client.post(
        f"/maintenance/{item['id']}",
        data={"_csrf": token, "title": "Bytt filter", "expected_start_date": "2026-09-01"},
    )
    assert updated.status_code == 303
    async with db(settings) as conn:
        after = await maint.get_work(conn, item["id"])
    assert after["status"] == "planned"
    assert after["expected_start_date"] == "2026-09-01"


@pytest.mark.asyncio
async def test_mark_started(
    auth_client: httpx.AsyncClient, settings: Settings
) -> None:
    """Marking an item as started moves it to in progress."""
    token = auth_client.cookies["home_csrf"]
    await auth_client.post(
        "/maintenance",
        data={"_csrf": token, "title": "Vask", "expected_start_date": "2026-09-01"},
    )
    async with db(settings) as conn:
        item = next(w for w in await maint.list_work(conn) if w["title"] == "Vask")
    started = await auth_client.post(f"/maintenance/{item['id']}/start", data={"_csrf": token})
    assert started.status_code == 303
    async with db(settings) as conn:
        after = await maint.get_work(conn, item["id"])
    assert after["status"] == "in_progress"


@pytest.mark.asyncio
async def test_create_requires_title(auth_client: httpx.AsyncClient) -> None:
    """Creating an item without a title is rejected."""
    token = auth_client.cookies["home_csrf"]
    response = await auth_client.post("/maintenance", data={"_csrf": token, "title": "  "})
    assert response.status_code == 400
