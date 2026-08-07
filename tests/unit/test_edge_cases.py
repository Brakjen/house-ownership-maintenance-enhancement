"""Additional edge-case unit tests (Polish, T046)."""

from __future__ import annotations

import pytest

from home.auth import service
from home.config import Settings
from home.db import db


@pytest.mark.asyncio
async def test_regenerate_recovery_invalidates_old_code(migrated: Settings) -> None:
    """Regenerating the recovery code invalidates the previous one."""
    async with db(migrated) as conn:
        await service.create_account(conn, "owner", "a-long-password", "OLDCODE12345")
        await conn.commit()
        new_code = await service.regenerate_recovery_code(conn, migrated)
        await conn.commit()

        old_works = await service.reset_password_with_recovery(
            conn, "owner", "OLDCODE12345", "a-new-long-password"
        )
        assert old_works is False
        new_works = await service.reset_password_with_recovery(
            conn, "owner", new_code, "a-new-long-password"
        )
        await conn.commit()
        assert new_works is True


@pytest.mark.asyncio
async def test_failed_login_counter_resets_on_success(migrated: Settings) -> None:
    """A successful sign-in clears the accumulated failed-login count."""
    async with db(migrated) as conn:
        await service.create_account(conn, "owner", "a-long-password", "CODE12345678")
        await conn.commit()
        await service.authenticate(conn, migrated, "owner", "wrong")
        await service.authenticate(conn, migrated, "owner", "wrong")
        await conn.commit()

        ok, _ = await service.authenticate(conn, migrated, "owner", "a-long-password")
        assert ok is True
        account = await service.get_account(conn)
        assert account["failed_login_count"] == 0
        await conn.commit()
