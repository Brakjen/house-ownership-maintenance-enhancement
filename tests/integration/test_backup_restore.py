"""Backup and restore drill (User Story 5).

Verifies that a backup captures the database and attachment files and that a
restore recovers both after simulated data loss (FR-020..FR-023, SC-007).
"""

from __future__ import annotations

from pathlib import Path

import pytest

from home import backup
from home.auth import service
from home.config import Settings
from home.db import db


@pytest.mark.asyncio
async def test_backup_and_restore_recovers_data_and_files(
    migrated: Settings, tmp_path: Path
) -> None:
    """A delete-and-restore cycle recovers both database rows and uploaded files."""
    # Seed a database row and an attachment file.
    async with db(migrated) as conn:
        await service.create_account(conn, "owner", "a-long-password", "RECOVERYCODEXX")
        await conn.commit()
    attachments = Path(migrated.attachments_dir)
    attachments.mkdir(parents=True, exist_ok=True)
    (attachments / "report.txt").write_text("tilstandsrapport", encoding="utf-8")

    backup_dir = tmp_path / "backup"
    await backup.create_backup(migrated, str(backup_dir))

    # Simulate total loss of the row and the file.
    async with db(migrated) as conn:
        await conn.execute("DELETE FROM account")
        await conn.commit()
    (attachments / "report.txt").unlink()

    await backup.restore_backup(migrated, str(backup_dir))

    async with db(migrated) as conn:
        account = await service.get_account(conn)
    assert account is not None
    assert (attachments / "report.txt").read_text(encoding="utf-8") == "tilstandsrapport"
