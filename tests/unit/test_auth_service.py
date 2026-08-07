"""Unit tests for the authentication service (User Story 1)."""

from __future__ import annotations

import string

import pytest

from home.auth import service
from home.config import Settings
from home.db import db


@pytest.mark.asyncio
async def test_password_hash_roundtrip() -> None:
    """A hashed password verifies for the correct secret and rejects others."""
    stored = service.hash_secret("correct horse battery")
    assert service.verify_secret(stored, "correct horse battery") is True
    assert service.verify_secret(stored, "wrong password") is False


def test_generate_recovery_code_length_and_charset() -> None:
    """Recovery codes have the requested length and use base32 characters."""
    code = service.generate_recovery_code(24)
    assert len(code) == 24
    allowed = set(string.ascii_uppercase + "234567")
    assert set(code) <= allowed


def test_password_error(settings: Settings) -> None:
    """Passwords shorter than the minimum are rejected; valid ones pass."""
    assert service.password_error(settings, "short") == "error.password_too_short"
    assert service.password_error(settings, "a-long-enough-password") is None


@pytest.mark.asyncio
async def test_authenticate_success_and_failure(migrated: Settings) -> None:
    """Correct credentials authenticate; wrong ones do not."""
    async with db(migrated) as conn:
        await service.create_account(conn, "owner", "a-long-password", "RECOVERYCODE")
        await conn.commit()
        ok, locked = await service.authenticate(conn, migrated, "owner", "a-long-password")
        assert ok is True and locked is False
        ok, locked = await service.authenticate(conn, migrated, "owner", "nope")
        assert ok is False and locked is False
        await conn.commit()


@pytest.mark.asyncio
async def test_lockout_after_threshold(migrated: Settings) -> None:
    """The account locks after the configured number of failed attempts."""
    async with db(migrated) as conn:
        await service.create_account(conn, "owner", "a-long-password", "RECOVERYCODE")
        await conn.commit()
        locked = False
        for _ in range(migrated.lockout_threshold):
            _, locked = await service.authenticate(conn, migrated, "owner", "bad")
        await conn.commit()
        assert locked is True
        # Even the correct password is refused while locked.
        ok, locked = await service.authenticate(conn, migrated, "owner", "a-long-password")
        assert ok is False and locked is True
        await conn.commit()


@pytest.mark.asyncio
async def test_session_lifecycle_and_expiry(migrated: Settings) -> None:
    """Sessions load while valid, are refused when expired, and delete on demand."""
    async with db(migrated) as conn:
        session_id = await service.create_session(conn, migrated)
        await conn.commit()
        assert await service.load_session(conn, migrated, session_id) is not None

        # Force expiry into the past and confirm the session is rejected + removed.
        await conn.execute(
            "UPDATE session SET expires_at = datetime('now', '-1 hour') WHERE id = ?",
            (session_id,),
        )
        await conn.commit()
        assert await service.load_session(conn, migrated, session_id) is None

        new_id = await service.create_session(conn, migrated)
        await service.delete_session(conn, new_id)
        await conn.commit()
        assert await service.load_session(conn, migrated, new_id) is None


@pytest.mark.asyncio
async def test_reset_password_with_recovery(migrated: Settings) -> None:
    """A valid recovery code resets the password; an invalid one does not."""
    async with db(migrated) as conn:
        await service.create_account(conn, "owner", "a-long-password", "MYRECOVERYCODE")
        await conn.commit()
        bad = await service.reset_password_with_recovery(
            conn, "owner", "WRONGCODE", "a-new-long-password"
        )
        assert bad is False
        good = await service.reset_password_with_recovery(
            conn, "owner", "MYRECOVERYCODE", "a-new-long-password"
        )
        await conn.commit()
        assert good is True
        ok, _ = await service.authenticate(conn, migrated, "owner", "a-new-long-password")
        assert ok is True
        await conn.commit()
