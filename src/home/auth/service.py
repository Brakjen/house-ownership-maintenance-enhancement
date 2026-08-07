"""Authentication service: credentials, recovery codes, sessions, and lockout.

Implements the security behavior for User Story 1 and its clarified parameters:
argon2 password/recovery hashing, one-shown recovery code, server-side sessions
with idle expiry, and failed-login lockout. Concrete parameters come from
:class:`home.config.Settings`.
"""

from __future__ import annotations

import base64
import secrets
from datetime import UTC, datetime, timedelta

import aiosqlite
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

from home import audit
from home.config import Settings

_hasher = PasswordHasher()


def _now() -> datetime:
    """Return the current time as a timezone-aware UTC datetime.

    Returns:
        datetime: The current instant in UTC.
    """
    return datetime.now(UTC)


def _parse(value: str) -> datetime:
    """Parse an ISO-8601 timestamp, treating naive values as UTC.

    Args:
        value: An ISO-8601 timestamp string.

    Returns:
        datetime: The parsed timezone-aware datetime (UTC when no offset present).
    """
    parsed = datetime.fromisoformat(value)
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=UTC)
    return parsed


def hash_secret(secret: str) -> str:
    """Hash a password or recovery code with argon2.

    Args:
        secret: The plaintext secret to hash.

    Returns:
        str: The argon2 hash, safe to store; the plaintext cannot be recovered.
    """
    return _hasher.hash(secret)


def verify_secret(stored_hash: str, secret: str) -> bool:
    """Verify a plaintext secret against a stored argon2 hash.

    Args:
        stored_hash: The argon2 hash previously produced by :func:`hash_secret`.
        secret: The plaintext secret to check.

    Returns:
        bool: True if the secret matches the hash, otherwise False.
    """
    try:
        return _hasher.verify(stored_hash, secret)
    except VerifyMismatchError:
        return False


def generate_recovery_code(length: int) -> str:
    """Generate a high-entropy, human-storable recovery code.

    The code is uppercase base32 (A–Z, 2–7) so it is unambiguous to copy into a
    password manager. Twenty-four characters carry roughly 120 bits of entropy.

    Args:
        length: The desired number of characters in the returned code.

    Returns:
        str: A random recovery code of the requested length.
    """
    num_bytes = (length * 5) // 8 + 1
    raw = base64.b32encode(secrets.token_bytes(num_bytes)).decode("ascii")
    return raw.replace("=", "")[:length]


def password_error(settings: Settings, password: str) -> str | None:
    """Validate a candidate password against the configured policy.

    Args:
        settings: Application settings carrying the minimum length.
        password: The candidate plaintext password.

    Returns:
        str | None: An i18n error key when invalid, otherwise None.
    """
    if len(password) < settings.password_min_length:
        return "error.password_too_short"
    return None


async def account_exists(conn: aiosqlite.Connection) -> bool:
    """Return whether the single homeowner account has been created.

    Args:
        conn: An open database connection.

    Returns:
        bool: True if an account row exists, otherwise False.
    """
    cursor = await conn.execute("SELECT 1 FROM account WHERE id = 1")
    return await cursor.fetchone() is not None


async def get_account(conn: aiosqlite.Connection) -> aiosqlite.Row | None:
    """Fetch the single homeowner account row.

    Args:
        conn: An open database connection.

    Returns:
        aiosqlite.Row | None: The account row, or None if setup has not run.
    """
    cursor = await conn.execute("SELECT * FROM account WHERE id = 1")
    return await cursor.fetchone()


async def create_account(
    conn: aiosqlite.Connection, username: str, password: str, recovery_code: str
) -> None:
    """Create the single homeowner account and the household singleton.

    Callers must commit the transaction. The recovery code is stored only as an
    argon2 hash; the plaintext is displayed once by the caller and never persisted.

    Args:
        conn: An open database connection.
        username: The chosen username (assumed non-empty and validated by caller).
        password: The chosen plaintext password (assumed policy-valid).
        recovery_code: The plaintext recovery code to hash and store.

    Returns:
        None
    """
    now = _now().isoformat()
    await conn.execute(
        "INSERT INTO account (id, username, password_hash, recovery_code_hash,"
        " failed_login_count, locked_until, password_updated_at, created_at)"
        " VALUES (1, ?, ?, ?, 0, NULL, ?, ?)",
        (username, hash_secret(password), hash_secret(recovery_code), now, now),
    )
    await conn.execute(
        "INSERT OR IGNORE INTO household (id, name, created_at) VALUES (1, NULL, ?)",
        (now,),
    )


async def authenticate(
    conn: aiosqlite.Connection, settings: Settings, username: str, password: str
) -> tuple[bool, bool]:
    """Attempt to authenticate the homeowner, applying lockout rules.

    On success the failed-login counter and lockout are cleared. On failure the
    counter is incremented and, once it reaches the configured threshold, the
    account is locked for the configured duration. Audit events are written.
    The caller must commit the transaction.

    Args:
        conn: An open database connection.
        settings: Application settings carrying the lockout parameters.
        username: The submitted username.
        password: The submitted plaintext password.

    Returns:
        tuple[bool, bool]: ``(ok, locked)`` where ``ok`` is True on successful
        authentication and ``locked`` is True when the account is currently locked.
    """
    account = await get_account(conn)
    if account is None:
        return (False, False)

    if account["locked_until"] is not None and _parse(account["locked_until"]) > _now():
        await audit.record_event(conn, audit.LOGIN_FAILURE, "locked")
        return (False, True)

    if account["username"] == username and verify_secret(
        account["password_hash"], password
    ):
        await conn.execute(
            "UPDATE account SET failed_login_count = 0, locked_until = NULL WHERE id = 1"
        )
        await audit.record_event(conn, audit.LOGIN_SUCCESS)
        return (True, False)

    new_count = int(account["failed_login_count"]) + 1
    locked_until = None
    locked = False
    if new_count >= settings.lockout_threshold:
        locked_until = (_now() + timedelta(minutes=settings.lockout_minutes)).isoformat()
        locked = True
        await audit.record_event(conn, audit.LOCKOUT, f"count={new_count}")
    await conn.execute(
        "UPDATE account SET failed_login_count = ?, locked_until = ? WHERE id = 1",
        (new_count, locked_until),
    )
    await audit.record_event(conn, audit.LOGIN_FAILURE, f"count={new_count}")
    return (False, locked)


async def create_session(conn: aiosqlite.Connection, settings: Settings) -> str:
    """Create a new server-side session and return its identifier.

    Args:
        conn: An open database connection.
        settings: Application settings carrying the idle-timeout window.

    Returns:
        str: The opaque session identifier to store in the client cookie.
    """
    session_id = secrets.token_urlsafe(32)
    now = _now()
    expires = now + timedelta(minutes=settings.idle_minutes)
    await conn.execute(
        "INSERT INTO session (id, created_at, last_seen_at, expires_at)"
        " VALUES (?, ?, ?, ?)",
        (session_id, now.isoformat(), now.isoformat(), expires.isoformat()),
    )
    return session_id


async def load_session(
    conn: aiosqlite.Connection, settings: Settings, session_id: str | None
) -> aiosqlite.Row | None:
    """Load a session by id, enforcing idle expiry and sliding the window.

    Expired sessions are deleted and treated as absent. Valid sessions have their
    ``last_seen_at`` and ``expires_at`` refreshed. The caller must commit.

    Args:
        conn: An open database connection.
        settings: Application settings carrying the idle-timeout window.
        session_id: The session identifier from the client cookie, if any.

    Returns:
        aiosqlite.Row | None: The valid session row, or None when missing/expired.
    """
    if not session_id:
        return None
    cursor = await conn.execute("SELECT * FROM session WHERE id = ?", (session_id,))
    row = await cursor.fetchone()
    if row is None:
        return None
    if _parse(row["expires_at"]) <= _now():
        await conn.execute("DELETE FROM session WHERE id = ?", (session_id,))
        return None
    now = _now()
    expires = now + timedelta(minutes=settings.idle_minutes)
    await conn.execute(
        "UPDATE session SET last_seen_at = ?, expires_at = ? WHERE id = ?",
        (now.isoformat(), expires.isoformat(), session_id),
    )
    return row


async def delete_session(conn: aiosqlite.Connection, session_id: str | None) -> None:
    """Delete a session, ending it immediately (sign-out).

    Args:
        conn: An open database connection.
        session_id: The session identifier to delete, if any.

    Returns:
        None
    """
    if session_id:
        await conn.execute("DELETE FROM session WHERE id = ?", (session_id,))


async def reset_password_with_recovery(
    conn: aiosqlite.Connection,
    username: str,
    recovery_code: str,
    new_password: str,
) -> bool:
    """Reset the password when the supplied recovery code is valid.

    On success the password is updated, the failed-login counter and lockout are
    cleared, and audit events are recorded. The caller must commit.

    Args:
        conn: An open database connection.
        username: The submitted username (must match the account).
        recovery_code: The submitted plaintext recovery code.
        new_password: The new plaintext password (assumed policy-valid).

    Returns:
        bool: True when the reset succeeded, False when username/code did not match.
    """
    account = await get_account(conn)
    if account is None or account["username"] != username:
        return False
    if not verify_secret(account["recovery_code_hash"], recovery_code):
        return False
    await conn.execute(
        "UPDATE account SET password_hash = ?, password_updated_at = ?,"
        " failed_login_count = 0, locked_until = NULL WHERE id = 1",
        (hash_secret(new_password), _now().isoformat()),
    )
    await audit.record_event(conn, audit.RECOVERY_USED)
    await audit.record_event(conn, audit.PASSWORD_RESET)
    return True


async def regenerate_recovery_code(conn: aiosqlite.Connection, settings: Settings) -> str:
    """Generate a fresh recovery code, invalidating the previous one.

    Args:
        conn: An open database connection.
        settings: Application settings carrying the recovery-code length.

    Returns:
        str: The new plaintext recovery code to display once to the homeowner.
    """
    code = generate_recovery_code(settings.recovery_code_length)
    await conn.execute(
        "UPDATE account SET recovery_code_hash = ? WHERE id = 1",
        (hash_secret(code),),
    )
    return code
