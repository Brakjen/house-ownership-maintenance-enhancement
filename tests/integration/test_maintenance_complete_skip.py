"""Integration tests for completing and skipping work (User Stories 3 and 4)."""

from __future__ import annotations

import httpx
import pytest

from home.config import Settings
from home.db import db
from home.household import service as household_service
from home.maintenance import service as maint


@pytest.mark.asyncio
async def test_complete_requires_cost_and_responsible(
    auth_client: httpx.AsyncClient, settings: Settings
) -> None:
    """Completion needs an actual cost and a responsible member; zero cost is ok."""
    token = auth_client.cookies["home_csrf"]
    await auth_client.post(
        "/maintenance",
        data={"_csrf": token, "title": "Job", "expected_start_date": "2026-09-01"},
    )
    async with db(settings) as conn:
        item = next(w for w in await maint.list_work(conn) if w["title"] == "Job")
        member_id = await household_service.create_member(conn, "Ola", None, None)
        await conn.commit()

    missing_cost = await auth_client.post(
        f"/maintenance/{item['id']}/complete",
        data={"_csrf": token, "responsible_member_id": str(member_id)},
    )
    assert missing_cost.status_code == 400

    missing_responsible = await auth_client.post(
        f"/maintenance/{item['id']}/complete",
        data={"_csrf": token, "actual_cost": "100"},
    )
    assert missing_responsible.status_code == 400

    completed = await auth_client.post(
        f"/maintenance/{item['id']}/complete",
        data={
            "_csrf": token,
            "actual_cost": "0",
            "responsible_member_id": str(member_id),
            "completed_at": "2026-09-02",
        },
    )
    assert completed.status_code == 303
    async with db(settings) as conn:
        done = await maint.get_work(conn, item["id"])
    assert done["status"] == "completed"
    assert done["actual_cost_ore"] == 0


@pytest.mark.asyncio
async def test_skip_is_retained_and_distinct(
    auth_client: httpx.AsyncClient, settings: Settings
) -> None:
    """A skipped item leaves the active list but remains in history."""
    token = auth_client.cookies["home_csrf"]
    await auth_client.post(
        "/maintenance",
        data={"_csrf": token, "title": "SkipMe", "expected_start_date": "2026-09-01"},
    )
    async with db(settings) as conn:
        item = next(w for w in await maint.list_work(conn) if w["title"] == "SkipMe")
    skipped = await auth_client.post(f"/maintenance/{item['id']}/skip", data={"_csrf": token})
    assert skipped.status_code == 303
    async with db(settings) as conn:
        after = await maint.get_work(conn, item["id"])
        active = await maint.list_work(conn)
        everything = await maint.list_work(conn, include_done=True)
    assert after["status"] == "skipped"
    assert all(w["id"] != item["id"] for w in active)
    assert any(w["id"] == item["id"] for w in everything)


@pytest.mark.asyncio
async def test_reopen_completed_returns_to_active(
    auth_client: httpx.AsyncClient, settings: Settings
) -> None:
    """Reopening a completed item restores an active status and logs the event."""
    token = auth_client.cookies["home_csrf"]
    async with db(settings) as conn:
        member_id = await household_service.create_member(conn, "Kari", None, None)
        await conn.commit()
    await auth_client.post(
        "/maintenance",
        data={"_csrf": token, "title": "Attende", "expected_start_date": "2030-05-01"},
    )
    async with db(settings) as conn:
        item = next(
            w for w in await maint.list_one_off_items(conn) if w["title"] == "Attende"
        )
    await auth_client.post(
        f"/maintenance/{item['id']}/complete",
        data={
            "_csrf": token,
            "completed_at": "2030-05-02",
            "actual_cost": "100",
            "responsible_member_id": str(member_id),
        },
    )
    reopened = await auth_client.post(
        f"/maintenance/{item['id']}/reopen", data={"_csrf": token}
    )
    assert reopened.status_code == 303
    async with db(settings) as conn:
        row = await maint.get_work(conn, item["id"])
        history = await maint.work_history(conn, item["id"])
    assert row["status"] == "planned"
    assert row["completed_at"] is None
    assert any(h["event_type"] == "reopened" for h in history)
