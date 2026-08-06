"""Integration tests for the authentication routes (User Story 1)."""

from __future__ import annotations

import httpx
import pytest

from home.auth import service
from home.config import Settings
from home.db import db


@pytest.mark.asyncio
async def test_auth_gate_redirects_to_login(client: httpx.AsyncClient) -> None:
    """Unauthenticated access to a protected page redirects to /login."""
    response = await client.get("/")
    assert response.status_code == 303
    assert response.headers["location"] == "/login"


@pytest.mark.asyncio
async def test_setup_creates_account_and_signs_in(client: httpx.AsyncClient) -> None:
    """First-run setup creates the account, shows a recovery code, and signs in."""
    await client.get("/setup")
    token = client.cookies["home_csrf"]
    response = await client.post(
        "/setup",
        data={
            "_csrf": token,
            "username": "owner",
            "password": "a-long-password",
            "confirm_password": "a-long-password",
        },
    )
    assert response.status_code == 200
    assert "home_session" in client.cookies  # signed in
    # Setup is now closed and the dashboard is reachable.
    assert (await client.get("/setup")).status_code == 303
    assert (await client.get("/")).status_code == 200


@pytest.mark.asyncio
async def test_setup_rejects_mismatched_passwords(client: httpx.AsyncClient) -> None:
    """Setup is rejected when the password and confirmation differ."""
    await client.get("/setup")
    token = client.cookies["home_csrf"]
    response = await client.post(
        "/setup",
        data={
            "_csrf": token,
            "username": "owner",
            "password": "a-long-password",
            "confirm_password": "different-password",
        },
    )
    assert response.status_code == 400
    assert "home_session" not in client.cookies


@pytest.mark.asyncio
async def test_login_success_grants_access(
    client: httpx.AsyncClient, settings: Settings
) -> None:
    """Valid credentials start a session and unlock the dashboard."""
    async with db(settings) as conn:
        await service.create_account(conn, "owner", "a-long-password", "RECOVERYCODEXX")
        await conn.commit()
    await client.get("/login")
    token = client.cookies["home_csrf"]
    response = await client.post(
        "/login",
        data={"_csrf": token, "username": "owner", "password": "a-long-password"},
    )
    assert response.status_code == 303
    assert response.headers["location"] == "/"
    assert (await client.get("/")).status_code == 200


@pytest.mark.asyncio
async def test_login_wrong_password_rejected(
    client: httpx.AsyncClient, settings: Settings
) -> None:
    """An incorrect password is rejected with 401 and no session."""
    async with db(settings) as conn:
        await service.create_account(conn, "owner", "a-long-password", "RECOVERYCODEXX")
        await conn.commit()
    await client.get("/login")
    token = client.cookies["home_csrf"]
    response = await client.post(
        "/login", data={"_csrf": token, "username": "owner", "password": "wrong"}
    )
    assert response.status_code == 401
    assert "home_session" not in client.cookies


@pytest.mark.asyncio
async def test_recovery_reset_flow(
    client: httpx.AsyncClient, settings: Settings
) -> None:
    """A valid recovery code resets the password so the new one works."""
    async with db(settings) as conn:
        await service.create_account(conn, "owner", "old-long-password", "MYRECOVERYCODE1")
        await conn.commit()
    await client.get("/reset")
    token = client.cookies["home_csrf"]
    reset_response = await client.post(
        "/reset",
        data={
            "_csrf": token,
            "username": "owner",
            "recovery_code": "MYRECOVERYCODE1",
            "new_password": "a-new-long-password",
        },
    )
    assert reset_response.status_code == 200
    login_response = await client.post(
        "/login",
        data={"_csrf": token, "username": "owner", "password": "a-new-long-password"},
    )
    assert login_response.status_code == 303
    assert login_response.headers["location"] == "/"


@pytest.mark.asyncio
async def test_post_without_csrf_is_rejected(
    client: httpx.AsyncClient, settings: Settings
) -> None:
    """A state-changing POST without a valid CSRF token is refused."""
    async with db(settings) as conn:
        await service.create_account(conn, "owner", "a-long-password", "RECOVERYCODEXX")
        await conn.commit()
    await client.get("/login")
    response = await client.post(
        "/login", data={"username": "owner", "password": "a-long-password"}
    )
    assert response.status_code == 403
