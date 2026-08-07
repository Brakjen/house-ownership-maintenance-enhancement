"""Property profile service: read and upsert the single property profile.

All descriptive fields are optional, so a profile with minimal information is
valid (FR-008..FR-011). Exactly one profile row (``id = 1``) ever exists.
"""

from __future__ import annotations

from datetime import UTC, datetime

import aiosqlite

TEXT_FIELDS: list[str] = [
    "description",
    "address",
    "house_type",
    "construction_methods",
    "construction_materials",
    "roof",
    "foundation_drainage",
    "exterior",
    "heating",
    "electrical",
    "plumbing",
    "ventilation",
    "renovations",
    "known_problems",
    "notes",
]
"""Free-text profile columns (all optional)."""

ALL_FIELDS: list[str] = [*TEXT_FIELDS, "construction_year"]
"""All writable profile columns, including the numeric construction year."""


async def get_profile(conn: aiosqlite.Connection) -> aiosqlite.Row | None:
    """Fetch the single property profile row.

    Args:
        conn: An open database connection.

    Returns:
        aiosqlite.Row | None: The profile row, or None when it has not been created.
    """
    cursor = await conn.execute("SELECT * FROM property_profile WHERE id = 1")
    return await cursor.fetchone()


async def upsert_profile(
    conn: aiosqlite.Connection, values: dict[str, str | int | None]
) -> None:
    """Create or update the single property profile.

    Args:
        conn: An open database connection.
        values: Mapping of column name to value for every column in
            :data:`ALL_FIELDS`; missing keys are treated as NULL.

    Returns:
        None
    """
    now = datetime.now(UTC).isoformat()
    existing = await get_profile(conn)
    payload = tuple(values.get(col) for col in ALL_FIELDS)
    if existing is None:
        columns = ", ".join(["id", *ALL_FIELDS, "created_at", "updated_at"])
        marks = ", ".join(["1", *["?"] * len(ALL_FIELDS), "?", "?"])
        await conn.execute(
            f"INSERT INTO property_profile ({columns}) VALUES ({marks})",
            (*payload, now, now),
        )
    else:
        assignments = ", ".join(f"{col} = ?" for col in ALL_FIELDS)
        await conn.execute(
            f"UPDATE property_profile SET {assignments}, updated_at = ? WHERE id = 1",
            (*payload, now),
        )
