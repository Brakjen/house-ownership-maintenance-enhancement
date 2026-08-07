"""Append-only audit and observability event log.

Records key security and durability events (sign-in outcomes, lockout, password
reset, recovery-code use, backup completed, restore performed) to satisfy FR-030
and to support the "trust it works" expectation for backup/restore.
"""

from __future__ import annotations

import aiosqlite

# Canonical event-type constants used across the application.
LOGIN_SUCCESS = "login_success"
LOGIN_FAILURE = "login_failure"
LOCKOUT = "lockout"
PASSWORD_RESET = "password_reset"
RECOVERY_USED = "recovery_used"
BACKUP_COMPLETED = "backup_completed"
RESTORE_PERFORMED = "restore_performed"


async def record_event(
    conn: aiosqlite.Connection, event_type: str, detail: str | None = None
) -> None:
    """Append a single audit event using an existing connection.

    The caller is responsible for committing the surrounding transaction so the
    event is recorded atomically with the action it describes.

    Args:
        conn: An open database connection.
        event_type: One of the module-level event-type constants.
        detail: Optional non-sensitive context; never include credentials.

    Returns:
        None
    """
    await conn.execute(
        "INSERT INTO audit_event (event_type, occurred_at, detail)"
        " VALUES (?, datetime('now'), ?)",
        (event_type, detail),
    )


async def list_events(
    conn: aiosqlite.Connection, limit: int = 100
) -> list[aiosqlite.Row]:
    """Return the most recent audit events, newest first.

    Args:
        conn: An open database connection.
        limit: Maximum number of events to return.

    Returns:
        list[aiosqlite.Row]: Rows with ``event_type``, ``occurred_at`` and ``detail``.
    """
    cursor = await conn.execute(
        "SELECT event_type, occurred_at, detail FROM audit_event"
        " ORDER BY id DESC LIMIT ?",
        (limit,),
    )
    return list(await cursor.fetchall())
