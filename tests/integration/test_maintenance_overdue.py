"""Integration tests for overdue derivation and postpone (User Stories 5 and 6)."""

from __future__ import annotations

from datetime import date, timedelta

import httpx
import pytest

from home.config import Settings
from home.db import db
from home.maintenance import service as maint


@pytest.mark.asyncio
async def test_overdue_then_cleared_by_postpone(
    auth_client: httpx.AsyncClient, settings: Settings
) -> None:
    """A past-due item is overdue, and postponing to the future clears it."""
    token = auth_client.cookies["home_csrf"]
    past = (date.today() - timedelta(days=10)).isoformat()
    await auth_client.post(
        "/maintenance", data={"_csrf": token, "title": "Late", "expected_start_date": past}
    )
    async with db(settings) as conn:
        item = next(w for w in await maint.list_work(conn) if w["title"] == "Late")
    assert maint.is_overdue(item, date.today()) is True

    future = (date.today() + timedelta(days=10)).isoformat()
    moved = await auth_client.post(
        f"/maintenance/{item['id']}/postpone", data={"_csrf": token, "new_date": future}
    )
    assert moved.status_code == 303
    async with db(settings) as conn:
        after = await maint.get_work(conn, item["id"])
    assert after["expected_start_date"] == future
    assert maint.is_overdue(after, date.today()) is False


@pytest.mark.asyncio
async def test_future_item_not_overdue(
    auth_client: httpx.AsyncClient, settings: Settings
) -> None:
    """An item with a future start date is not overdue."""
    token = auth_client.cookies["home_csrf"]
    future = (date.today() + timedelta(days=30)).isoformat()
    await auth_client.post(
        "/maintenance", data={"_csrf": token, "title": "Future", "expected_start_date": future}
    )
    async with db(settings) as conn:
        item = next(w for w in await maint.list_work(conn) if w["title"] == "Future")
    assert maint.is_overdue(item, date.today()) is False
