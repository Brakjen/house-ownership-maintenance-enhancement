"""Property areas service: seeded defaults plus create/rename/archive.

Areas organize later work; archived areas are retained, never hard-deleted
(FR-014..FR-016, Constitution V).
"""

from __future__ import annotations

from datetime import UTC, datetime

import aiosqlite

DEFAULT_AREAS: list[str] = [
    "Våtrom",
    "Kjøkken",
    "Opphaldsrom",
    "Soverom",
    "Fasade og utvendig",
    "Tak og drenering",
    "Grunnmur og fundament",
    "Tekniske system",
    "Garasje og lager",
    "Hage og uteområde",
    "Generelt",
]
"""Default property areas (Nynorsk) seeded at first-run setup."""


async def seed_default_areas(conn: aiosqlite.Connection) -> None:
    """Insert the default property areas if none exist yet.

    Idempotent: does nothing when any area already exists, so re-running setup or
    calling it twice will not duplicate areas.

    Args:
        conn: An open database connection.

    Returns:
        None
    """
    cursor = await conn.execute("SELECT COUNT(*) AS n FROM property_area")
    row = await cursor.fetchone()
    if row is not None and int(row["n"]) > 0:
        return
    now = datetime.now(UTC).isoformat()
    for index, name in enumerate(DEFAULT_AREAS):
        await conn.execute(
            "INSERT INTO property_area (name, is_seeded, sort_order, created_at,"
            " updated_at) VALUES (?, 1, ?, ?, ?)",
            (name, index, now, now),
        )


async def list_areas(
    conn: aiosqlite.Connection, include_archived: bool = False
) -> list[aiosqlite.Row]:
    """List property areas ordered for display.

    Args:
        conn: An open database connection.
        include_archived: When True, include archived areas; otherwise only active.

    Returns:
        list[aiosqlite.Row]: Matching area rows ordered by ``sort_order`` then name.
    """
    query = "SELECT * FROM property_area"
    if not include_archived:
        query += " WHERE archived_at IS NULL"
    query += " ORDER BY sort_order, name"
    cursor = await conn.execute(query)
    return list(await cursor.fetchall())


async def create_area(conn: aiosqlite.Connection, name: str, sort_order: int = 0) -> int:
    """Create a custom property area.

    Args:
        conn: An open database connection.
        name: The area name (assumed non-empty; validated by the caller).
        sort_order: Display ordering hint.

    Returns:
        int: The id of the newly created area.
    """
    now = datetime.now(UTC).isoformat()
    cursor = await conn.execute(
        "INSERT INTO property_area (name, is_seeded, sort_order, created_at,"
        " updated_at) VALUES (?, 0, ?, ?, ?)",
        (name, sort_order, now, now),
    )
    return int(cursor.lastrowid)


async def update_area(conn: aiosqlite.Connection, area_id: int, name: str) -> None:
    """Rename a property area.

    Args:
        conn: An open database connection.
        area_id: The id of the area to rename.
        name: The new, non-empty name.

    Returns:
        None
    """
    await conn.execute(
        "UPDATE property_area SET name = ?, updated_at = ? WHERE id = ?",
        (name, datetime.now(UTC).isoformat(), area_id),
    )


async def set_archived(
    conn: aiosqlite.Connection, area_id: int, archived: bool
) -> None:
    """Archive or restore a property area (soft delete).

    Args:
        conn: An open database connection.
        area_id: The id of the area to update.
        archived: True to archive, False to restore.

    Returns:
        None
    """
    now = datetime.now(UTC).isoformat()
    archived_at = now if archived else None
    await conn.execute(
        "UPDATE property_area SET archived_at = ?, updated_at = ? WHERE id = ?",
        (archived_at, now, area_id),
    )
