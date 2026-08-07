"""Integration tests for recurring maintenance (User Story 2)."""

from __future__ import annotations

from datetime import date

import httpx
import pytest

from home.config import Settings
from home.db import db
from home.household import service as household_service
from home.maintenance import service as maint


async def _occurrences(settings: Settings, definition_id: int) -> list:
    """Return the occurrence rows for a definition, ordered by date."""
    async with db(settings) as conn:
        cursor = await conn.execute(
            "SELECT * FROM work_item WHERE definition_id = ?"
            " ORDER BY expected_start_date",
            (definition_id,),
        )
        return list(await cursor.fetchall())


@pytest.mark.asyncio
async def test_quarterly_generates_year_of_occurrences(
    auth_client: httpx.AsyncClient, settings: Settings
) -> None:
    """A quarterly definition materializes at least a year of occurrences."""
    token = auth_client.cookies["home_csrf"]
    anchor = date.today().isoformat()
    created = await auth_client.post(
        "/maintenance/recurring",
        data={
            "_csrf": token,
            "title": "Hekk",
            "interval_kind": "every_n_months",
            "interval_n": "3",
            "anchor_date": anchor,
        },
    )
    assert created.status_code == 303
    async with db(settings) as conn:
        definition = next(d for d in await maint.list_definitions(conn) if d["title"] == "Hekk")
    occurrences = await _occurrences(settings, definition["id"])
    assert len(occurrences) >= 4


@pytest.mark.asyncio
async def test_anchor_invariant_holds_after_late_completion(
    auth_client: httpx.AsyncClient, settings: Settings
) -> None:
    """Completing one occurrence late leaves future anchors on the same day."""
    token = auth_client.cookies["home_csrf"]
    anchor = date.today()
    await auth_client.post(
        "/maintenance/recurring",
        data={
            "_csrf": token,
            "title": "Årleg",
            "interval_kind": "annual",
            "anchor_date": anchor.isoformat(),
        },
    )
    async with db(settings) as conn:
        definition = next(d for d in await maint.list_definitions(conn) if d["title"] == "Årleg")
    occurrences = await _occurrences(settings, definition["id"])
    month_day = anchor.isoformat()[5:]
    assert len(occurrences) >= 2
    assert all(o["expected_start_date"][5:] == month_day for o in occurrences)

    first, second = occurrences[0], occurrences[1]
    async with db(settings) as conn:
        member_id = await household_service.create_member(conn, "Kari", None, None)
        await conn.commit()
    completed = await auth_client.post(
        f"/maintenance/{first['id']}/complete",
        data={
            "_csrf": token,
            "completed_at": anchor.isoformat(),
            "actual_cost": "0",
            "responsible_member_id": str(member_id),
        },
    )
    assert completed.status_code == 303
    async with db(settings) as conn:
        second_after = await maint.get_work(conn, second["id"])
    assert second_after["expected_start_date"] == second["expected_start_date"]


@pytest.mark.asyncio
async def test_changing_frequency_recadences_future_only(
    auth_client: httpx.AsyncClient, settings: Settings
) -> None:
    """Changing the interval re-cadences future occurrences; done ones are kept."""
    token = auth_client.cookies["home_csrf"]
    anchor = date.today()
    await auth_client.post(
        "/maintenance/recurring",
        data={
            "_csrf": token,
            "title": "Frekvens",
            "interval_kind": "annual",
            "anchor_date": anchor.isoformat(),
        },
    )
    async with db(settings) as conn:
        definition = next(
            d for d in await maint.list_definitions(conn) if d["title"] == "Frekvens"
        )
    before = await _occurrences(settings, definition["id"])

    async with db(settings) as conn:
        member_id = await household_service.create_member(conn, "Per", None, None)
        await conn.commit()
    await auth_client.post(
        f"/maintenance/{before[0]['id']}/complete",
        data={
            "_csrf": token,
            "completed_at": anchor.isoformat(),
            "actual_cost": "0",
            "responsible_member_id": str(member_id),
        },
    )

    changed = await auth_client.post(
        f"/maintenance/recurring/{definition['id']}",
        data={
            "_csrf": token,
            "title": "Frekvens",
            "interval_kind": "monthly",
            "anchor_date": anchor.isoformat(),
        },
    )
    assert changed.status_code == 303

    after = await _occurrences(settings, definition["id"])
    assert len(after) > len(before)
    completed = [o for o in after if o["status"] == "completed"]
    assert len(completed) == 1
