"""Shared pytest fixtures for the HOME test suite.

Provides isolated settings backed by a temporary database and attachments
directory, an application instance with migrations applied, and an httpx ASGI
client for integration tests.
"""

from __future__ import annotations

from collections.abc import AsyncIterator
from pathlib import Path

import httpx
import pytest
import pytest_asyncio
from starlette.applications import Starlette

from home.app import create_app
from home.config import ALLOWED_CONTENT_TYPES, Settings
from home.db import run_migrations


def make_settings(tmp_path: Path) -> Settings:
    """Build test settings backed by a temporary directory.

    Args:
        tmp_path: A pytest-provided temporary directory unique to the test.

    Returns:
        Settings: Settings with insecure cookies and small, deterministic values
        suitable for tests.
    """
    return Settings(
        db_path=str(tmp_path / "home.db"),
        session_secret="test-secret",
        idle_minutes=45,
        attachments_dir=str(tmp_path / "attachments"),
        max_upload_bytes=25 * 1024 * 1024,
        allowed_content_types=ALLOWED_CONTENT_TYPES,
        password_min_length=12,
        lockout_threshold=10,
        lockout_minutes=15,
        recovery_code_length=24,
        secure_cookies=False,
        debug=True,
    )


@pytest.fixture
def settings(tmp_path: Path) -> Settings:
    """Provide isolated application settings for a single test.

    Args:
        tmp_path: A pytest-provided temporary directory.

    Returns:
        Settings: The per-test settings.
    """
    return make_settings(tmp_path)


@pytest_asyncio.fixture
async def migrated(settings: Settings) -> Settings:
    """Apply database migrations and return the settings for DB-backed tests.

    Args:
        settings: The per-test settings.

    Returns:
        Settings: The same settings, with the schema created.
    """
    await run_migrations(settings)
    return settings


@pytest_asyncio.fixture
async def app(settings: Settings) -> Starlette:
    """Provide an application with migrations already applied.

    Args:
        settings: The per-test settings.

    Returns:
        Starlette: A configured application ready to serve requests.
    """
    await run_migrations(settings)
    return create_app(settings)


@pytest_asyncio.fixture
async def client(app: Starlette) -> AsyncIterator[httpx.AsyncClient]:
    """Provide an httpx client bound to the app via the ASGI transport.

    Redirects are not followed so tests can assert on 303 responses directly.

    Args:
        app: The application under test.

    Yields:
        httpx.AsyncClient: A client that persists cookies across requests.
    """
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(
        transport=transport, base_url="http://test", follow_redirects=False
    ) as test_client:
        yield test_client


@pytest_asyncio.fixture
async def auth_client(client: httpx.AsyncClient) -> httpx.AsyncClient:
    """Provide a client that has completed first-run setup and is signed in.

    Args:
        client: The base httpx client.

    Returns:
        httpx.AsyncClient: The same client with an active session and CSRF cookie.
    """
    await client.get("/setup")
    token = client.cookies["home_csrf"]
    await client.post(
        "/setup",
        data={
            "_csrf": token,
            "username": "owner",
            "password": "a-long-password",
            "confirm_password": "a-long-password",
        },
    )
    return client


async def csrf_token(test_client: httpx.AsyncClient, path: str) -> str:
    """Fetch a page so a CSRF cookie is issued, and return its value.

    Args:
        test_client: The httpx client whose cookie jar will receive the token.
        path: The page to GET (must render via the app's render helper).

    Returns:
        str: The CSRF token value now stored in the client's cookie jar.
    """
    await test_client.get(path)
    return test_client.cookies["home_csrf"]
