"""Integration tests for attachments (User Story 6)."""

from __future__ import annotations

import shutil
from pathlib import Path

import httpx
import pytest

from home import backup
from home.attachments import service
from home.config import Settings
from home.db import db

PNG_BYTES = b"\x89PNG\r\n\x1a\n" + b"0" * 64


@pytest.mark.asyncio
async def test_upload_download_and_reject(
    auth_client: httpx.AsyncClient, settings: Settings
) -> None:
    """A valid image uploads and downloads; an unsupported type is rejected."""
    token = auth_client.cookies["home_csrf"]
    uploaded = await auth_client.post(
        "/property_profile/1/attachments",
        data={"_csrf": token},
        files={"file": ("photo.png", PNG_BYTES, "image/png")},
    )
    assert uploaded.status_code == 303

    async with db(settings) as conn:
        rows = await service.list_for_owner(conn, "property_profile", 1)
    assert len(rows) == 1

    downloaded = await auth_client.get(f"/attachments/{rows[0]['id']}")
    assert downloaded.status_code == 200
    assert downloaded.content == PNG_BYTES

    rejected = await auth_client.post(
        "/property_profile/1/attachments",
        data={"_csrf": token},
        files={"file": ("note.txt", b"hei", "text/plain")},
    )
    assert rejected.status_code == 400


@pytest.mark.asyncio
async def test_attachment_survives_backup_restore(
    auth_client: httpx.AsyncClient, settings: Settings, tmp_path: Path
) -> None:
    """An uploaded file is recoverable after a backup-and-restore cycle."""
    token = auth_client.cookies["home_csrf"]
    await auth_client.post(
        "/property_profile/1/attachments",
        data={"_csrf": token},
        files={"file": ("photo.png", PNG_BYTES, "image/png")},
    )

    backup_dir = tmp_path / "bk"
    await backup.create_backup(settings, str(backup_dir))
    shutil.rmtree(settings.attachments_dir)
    await backup.restore_backup(settings, str(backup_dir))

    async with db(settings) as conn:
        rows = await service.list_for_owner(conn, "property_profile", 1)
    recovered = await auth_client.get(f"/attachments/{rows[0]['id']}")
    assert recovered.status_code == 200
    assert recovered.content == PNG_BYTES
