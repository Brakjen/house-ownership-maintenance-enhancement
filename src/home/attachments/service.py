"""Attachment service: validation and filesystem-backed object storage.

Files are validated by type and size (FR-018) and stored under the configured
attachments directory (a local stand-in for S3-compatible object storage). Only
metadata and the storage key are kept in the database.
"""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

import aiosqlite

from home.config import Settings


def validate(settings: Settings, content_type: str, size: int) -> str | None:
    """Check an upload against the allowed content types and size limit.

    Args:
        settings: Application settings carrying the allowed types and max size.
        content_type: The uploaded file's MIME type.
        size: The uploaded file's size in bytes.

    Returns:
        str | None: An i18n error key when the upload is rejected, otherwise None.
    """
    if content_type not in settings.allowed_content_types:
        return "attach.bad_type"
    if size > settings.max_upload_bytes:
        return "attach.too_large"
    return None


def file_path(settings: Settings, storage_key: str) -> Path:
    """Return the filesystem path for a stored attachment.

    Args:
        settings: Application settings carrying the attachments directory.
        storage_key: The stored object's key.

    Returns:
        Path: The path to the stored file.
    """
    return Path(settings.attachments_dir) / storage_key


async def store(
    conn: aiosqlite.Connection,
    settings: Settings,
    owner_type: str,
    owner_id: int,
    filename: str,
    content_type: str,
    data: bytes,
) -> int:
    """Persist an uploaded file and record its metadata.

    Args:
        conn: An open database connection (the caller commits).
        settings: Application settings carrying the attachments directory.
        owner_type: The owning record type (e.g. ``property_profile``).
        owner_id: The owning record id.
        filename: The original filename as uploaded.
        content_type: The validated MIME type.
        data: The file bytes to write.

    Returns:
        int: The id of the created attachment row.
    """
    storage_key = uuid4().hex
    path = file_path(settings, storage_key)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    now = datetime.now(UTC).isoformat()
    cursor = await conn.execute(
        "INSERT INTO attachment (owner_type, owner_id, original_filename,"
        " content_type, size_bytes, storage_key, created_at)"
        " VALUES (?, ?, ?, ?, ?, ?, ?)",
        (owner_type, owner_id, filename, content_type, len(data), storage_key, now),
    )
    return int(cursor.lastrowid)


async def get(conn: aiosqlite.Connection, attachment_id: int) -> aiosqlite.Row | None:
    """Fetch a single attachment row by id.

    Args:
        conn: An open database connection.
        attachment_id: The attachment id.

    Returns:
        aiosqlite.Row | None: The attachment row, or None when not found.
    """
    cursor = await conn.execute(
        "SELECT * FROM attachment WHERE id = ?", (attachment_id,)
    )
    return await cursor.fetchone()


async def list_for_owner(
    conn: aiosqlite.Connection, owner_type: str, owner_id: int
) -> list[aiosqlite.Row]:
    """List attachments belonging to a specific record.

    Args:
        conn: An open database connection.
        owner_type: The owning record type.
        owner_id: The owning record id.

    Returns:
        list[aiosqlite.Row]: The attachment rows, newest first.
    """
    cursor = await conn.execute(
        "SELECT * FROM attachment WHERE owner_type = ? AND owner_id = ?"
        " ORDER BY id DESC",
        (owner_type, owner_id),
    )
    return list(await cursor.fetchall())


async def delete(
    conn: aiosqlite.Connection, settings: Settings, attachment_id: int
) -> None:
    """Delete an attachment row and its stored file.

    Args:
        conn: An open database connection (the caller commits).
        settings: Application settings carrying the attachments directory.
        attachment_id: The attachment id to delete.

    Returns:
        None
    """
    row = await get(conn, attachment_id)
    if row is None:
        return
    path = file_path(settings, row["storage_key"])
    if path.exists():
        path.unlink()
    await conn.execute("DELETE FROM attachment WHERE id = ?", (attachment_id,))
