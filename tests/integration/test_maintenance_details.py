"""Integration tests for optional planning details and attachments (User Story 9)."""

from __future__ import annotations

import httpx
import pytest

from home.config import Settings
from home.db import db
from home.household import service as household_service
from home.maintenance import service as maint


@pytest.mark.asyncio
async def test_optional_fields_persist(
    auth_client: httpx.AsyncClient, settings: Settings
) -> None:
    """All optional planning fields are stored when supplied, and stay optional."""
    token = auth_client.cookies["home_csrf"]
    async with db(settings) as conn:
        member_id = await household_service.create_member(conn, "Ola", None, None)
        await conn.commit()

    resp = await auth_client.post(
        "/maintenance",
        data={
            "_csrf": token,
            "title": "Detaljert",
            "priority": "high",
            "estimated_cost": "1500,50",
            "instructions": "Bruk stige",
            "responsible_member_id": str(member_id),
            "notes": "Hugs hanskar",
            "related_equipment": "Takrenne",
        },
    )
    assert resp.status_code == 303

    async with db(settings) as conn:
        item = next(
            w for w in await maint.list_one_off_items(conn) if w["title"] == "Detaljert"
        )
    assert item["priority"] == "high"
    assert item["estimated_cost_ore"] == 150050
    assert item["instructions"] == "Bruk stige"
    assert item["responsible_member_id"] == member_id
    assert item["notes"] == "Hugs hanskar"
    assert item["related_equipment"] == "Takrenne"


@pytest.mark.asyncio
async def test_attachment_on_work_item(
    auth_client: httpx.AsyncClient, settings: Settings
) -> None:
    """A file can be attached to a work item and appears on its detail page."""
    token = auth_client.cookies["home_csrf"]
    await auth_client.post("/maintenance", data={"_csrf": token, "title": "Med vedlegg"})
    async with db(settings) as conn:
        item = next(
            w for w in await maint.list_one_off_items(conn) if w["title"] == "Med vedlegg"
        )

    upload = await auth_client.post(
        f"/work_item/{item['id']}/attachments",
        data={"_csrf": token},
        files={"file": ("note.pdf", b"%PDF-1.4 test", "application/pdf")},
    )
    assert upload.status_code == 303

    detail = await auth_client.get(f"/maintenance/{item['id']}")
    assert "note.pdf" in detail.text
