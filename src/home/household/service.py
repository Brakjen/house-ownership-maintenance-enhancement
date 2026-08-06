"""Household members service: records (not accounts) with soft-archive.

Members are referenced by later slices; archived members are retained, never
hard-deleted (FR-012, FR-013, Constitution V).
"""

from __future__ import annotations

from datetime import UTC, datetime

import aiosqlite


async def list_members(
    conn: aiosqlite.Connection, include_archived: bool = False
) -> list[aiosqlite.Row]:
    """List household members ordered by name.

    Args:
        conn: An open database connection.
        include_archived: When True, include archived members; otherwise only active.

    Returns:
        list[aiosqlite.Row]: Matching member rows.
    """
    query = "SELECT * FROM household_member"
    if not include_archived:
        query += " WHERE archived_at IS NULL"
    query += " ORDER BY name COLLATE NOCASE"
    cursor = await conn.execute(query)
    return list(await cursor.fetchall())


async def get_member(
    conn: aiosqlite.Connection, member_id: int
) -> aiosqlite.Row | None:
    """Fetch a single household member by id.

    Args:
        conn: An open database connection.
        member_id: The member id.

    Returns:
        aiosqlite.Row | None: The member row, or None when not found.
    """
    cursor = await conn.execute(
        "SELECT * FROM household_member WHERE id = ?", (member_id,)
    )
    return await cursor.fetchone()


async def create_member(
    conn: aiosqlite.Connection,
    name: str,
    relation: str | None,
    notes: str | None,
) -> int:
    """Create a household member.

    Args:
        conn: An open database connection.
        name: The member's name (assumed non-empty; validated by the caller).
        relation: Optional relationship label.
        notes: Optional free-text notes.

    Returns:
        int: The id of the newly created member.
    """
    now = datetime.now(UTC).isoformat()
    cursor = await conn.execute(
        "INSERT INTO household_member (name, relation, notes, created_at, updated_at)"
        " VALUES (?, ?, ?, ?, ?)",
        (name, relation, notes, now, now),
    )
    return int(cursor.lastrowid)


async def update_member(
    conn: aiosqlite.Connection,
    member_id: int,
    name: str,
    relation: str | None,
    notes: str | None,
) -> None:
    """Update a household member's details.

    Args:
        conn: An open database connection.
        member_id: The id of the member to update.
        name: The new, non-empty name.
        relation: Optional relationship label.
        notes: Optional free-text notes.

    Returns:
        None
    """
    await conn.execute(
        "UPDATE household_member SET name = ?, relation = ?, notes = ?, updated_at = ?"
        " WHERE id = ?",
        (name, relation, notes, datetime.now(UTC).isoformat(), member_id),
    )


async def set_archived(
    conn: aiosqlite.Connection, member_id: int, archived: bool
) -> None:
    """Archive or restore a household member (soft delete).

    Args:
        conn: An open database connection.
        member_id: The id of the member to update.
        archived: True to archive, False to restore.

    Returns:
        None
    """
    now = datetime.now(UTC).isoformat()
    archived_at = now if archived else None
    await conn.execute(
        "UPDATE household_member SET archived_at = ?, updated_at = ? WHERE id = ?",
        (archived_at, now, member_id),
    )
