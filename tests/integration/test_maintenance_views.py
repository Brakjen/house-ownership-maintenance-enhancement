"""Integration tests for the upcoming and calendar views (User Story 7)."""

from __future__ import annotations

import httpx
import pytest


async def _create_dated(client: httpx.AsyncClient, title: str, start_date: str) -> None:
    """Create a dated one-off maintenance item via the HTTP route."""
    token = client.cookies["home_csrf"]
    resp = await client.post(
        "/maintenance",
        data={"_csrf": token, "title": title, "expected_start_date": start_date},
    )
    assert resp.status_code == 303


@pytest.mark.asyncio
async def test_upcoming_is_ordered_by_date(auth_client: httpx.AsyncClient) -> None:
    """The upcoming list shows dated work earliest-first."""
    await _create_dated(auth_client, "Sein-oppgave", "2030-03-20")
    await _create_dated(auth_client, "Tidleg-oppgave", "2030-03-05")

    resp = await auth_client.get("/maintenance/upcoming")
    assert resp.status_code == 200
    body = resp.text
    assert body.index("Tidleg-oppgave") < body.index("Sein-oppgave")


@pytest.mark.asyncio
async def test_calendar_places_items_in_their_month(auth_client: httpx.AsyncClient) -> None:
    """The calendar shows items dated in the requested month and hides others."""
    await _create_dated(auth_client, "Mars-oppgave", "2030-03-12")
    await _create_dated(auth_client, "April-oppgave", "2030-04-10")

    resp = await auth_client.get("/maintenance/calendar?year=2030&month=3")
    assert resp.status_code == 200
    body = resp.text
    assert "Mars-oppgave" in body
    assert "April-oppgave" not in body
