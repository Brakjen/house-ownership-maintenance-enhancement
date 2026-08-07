"""Integration tests for the Norwegian (Nynorsk) interface (User Story 7)."""

from __future__ import annotations

import httpx
import pytest

from home.auth import service
from home.config import Settings
from home.db import db


@pytest.mark.asyncio
async def test_login_page_is_nynorsk(
    client: httpx.AsyncClient, settings: Settings
) -> None:
    """The sign-in page renders Nynorsk labels once an account exists."""
    async with db(settings) as conn:
        await service.create_account(conn, "owner", "a-long-password", "RECOVERYCODEXX")
        await conn.commit()
    response = await client.get("/login")
    assert response.status_code == 200
    assert "Logg inn" in response.text
    assert "Passord" in response.text


@pytest.mark.asyncio
async def test_dashboard_is_nynorsk(auth_client: httpx.AsyncClient) -> None:
    """The dashboard and primary navigation render Nynorsk labels."""
    response = await auth_client.get("/")
    assert response.status_code == 200
    assert "Oversikt" in response.text
    assert "Logg ut" in response.text


@pytest.mark.asyncio
async def test_areas_page_is_nynorsk(auth_client: httpx.AsyncClient) -> None:
    """The areas page renders Nynorsk labels and seeded area names."""
    response = await auth_client.get("/areas")
    assert response.status_code == 200
    assert "Område" in response.text
    assert "Kjøkken" in response.text
