"""Local backup and restore for the SQLite database and attachment files.

Provides a consistent, restorable snapshot of both the database (via SQLite's
backup API) and the attachments directory. In production, continuous database
replication is handled by Litestream (see ``litestream.yml``) and attachment
durability by object-storage versioning; this module powers the restore drill
and manual local backups, and records audit events (FR-030).

Usage:
    python -m home.backup create ./backups/latest
    python -m home.backup restore ./backups/latest
"""

from __future__ import annotations

import argparse
import asyncio
import shutil
import sqlite3
from pathlib import Path

from home import audit
from home.config import Settings, load_settings
from home.db import db


def _snapshot_database(source_path: str, target_path: str) -> None:
    """Write a consistent copy of a SQLite database using the backup API.

    Args:
        source_path: Path to the live database file to copy from.
        target_path: Path to write the standalone snapshot to.

    Returns:
        None
    """
    Path(target_path).parent.mkdir(parents=True, exist_ok=True)
    source = sqlite3.connect(source_path)
    try:
        target = sqlite3.connect(target_path)
        try:
            source.backup(target)
        finally:
            target.close()
    finally:
        source.close()


def _restore_database(snapshot_path: str, live_path: str) -> None:
    """Replace the live database file with a snapshot, clearing WAL sidecars.

    Args:
        snapshot_path: Path to the standalone snapshot to restore from.
        live_path: Path to the live database file to replace.

    Returns:
        None
    """
    for suffix in ("", "-wal", "-shm"):
        sidecar = Path(live_path + suffix)
        if sidecar.exists():
            sidecar.unlink()
    Path(live_path).parent.mkdir(parents=True, exist_ok=True)
    shutil.copy(snapshot_path, live_path)


def _mirror_directory(source: Path, target: Path) -> None:
    """Replace the target directory with a copy of the source directory.

    Args:
        source: The directory to copy (may not exist).
        target: The directory to replace with the copy.

    Returns:
        None
    """
    if target.exists():
        shutil.rmtree(target)
    if source.exists():
        shutil.copytree(source, target)


async def create_backup(settings: Settings, backup_dir: str) -> None:
    """Create a backup of the database and attachments into ``backup_dir``.

    Args:
        settings: Application settings providing the database and attachment paths.
        backup_dir: Destination directory for the snapshot.

    Returns:
        None
    """
    db_target = str(Path(backup_dir) / "home.db")
    await asyncio.to_thread(_snapshot_database, settings.db_path, db_target)
    await asyncio.to_thread(
        _mirror_directory,
        Path(settings.attachments_dir),
        Path(backup_dir) / "attachments",
    )
    async with db(settings) as conn:
        await audit.record_event(conn, audit.BACKUP_COMPLETED, f"dir={backup_dir}")
        await conn.commit()


async def restore_backup(settings: Settings, backup_dir: str) -> None:
    """Restore the database and attachments from a backup directory.

    Args:
        settings: Application settings providing the database and attachment paths.
        backup_dir: Source directory holding a previous snapshot.

    Returns:
        None
    """
    await asyncio.to_thread(
        _restore_database, str(Path(backup_dir) / "home.db"), settings.db_path
    )
    await asyncio.to_thread(
        _mirror_directory,
        Path(backup_dir) / "attachments",
        Path(settings.attachments_dir),
    )
    async with db(settings) as conn:
        await audit.record_event(conn, audit.RESTORE_PERFORMED, f"dir={backup_dir}")
        await conn.commit()


def main() -> None:
    """Run the backup/restore command-line interface.

    Parses ``create``/``restore`` plus a target directory and executes the
    corresponding coroutine against settings loaded from the environment.

    Returns:
        None
    """
    parser = argparse.ArgumentParser(description="HOME backup and restore")
    parser.add_argument("action", choices=["create", "restore"])
    parser.add_argument("directory", help="Backup directory")
    args = parser.parse_args()
    settings = load_settings()
    if args.action == "create":
        asyncio.run(create_backup(settings, args.directory))
    else:
        asyncio.run(restore_backup(settings, args.directory))


if __name__ == "__main__":
    main()
