"""SQLite access helpers and a minimal forward-only migration runner.

Each operation opens and closes its own connection via :func:`db`, keeping the
data layer simple and free of shared mutable state.
"""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

import aiosqlite

from home.config import Settings


def _migrations_dir() -> Path:
    """Return the directory that holds the SQL migration files.

    Returns:
        Path: Absolute path to the ``migrations`` directory bundled with the package.
    """
    return Path(__file__).parent / "migrations"


async def connect(settings: Settings) -> aiosqlite.Connection:
    """Open a new SQLite connection with the app's standard pragmas.

    Ensures the parent directory of the database file exists, sets a row factory
    that returns mapping-like rows, and enables foreign keys and WAL journaling.

    Args:
        settings: Application settings providing the database file path.

    Returns:
        aiosqlite.Connection: An open, configured database connection.
    """
    Path(settings.db_path).parent.mkdir(parents=True, exist_ok=True)
    conn = await aiosqlite.connect(settings.db_path)
    conn.row_factory = aiosqlite.Row
    await conn.execute("PRAGMA foreign_keys = ON")
    await conn.execute("PRAGMA journal_mode = WAL")
    return conn


@asynccontextmanager
async def db(settings: Settings) -> AsyncIterator[aiosqlite.Connection]:
    """Provide a connection as an async context manager that always closes.

    Args:
        settings: Application settings providing the database file path.

    Yields:
        aiosqlite.Connection: An open connection that is closed on exit.
    """
    conn = await connect(settings)
    try:
        yield conn
    finally:
        await conn.close()


async def run_migrations(settings: Settings) -> list[str]:
    """Apply any migration files not yet recorded as applied.

    Migration files are ``*.sql`` files in the package ``migrations`` directory,
    applied in lexicographic filename order. Applied filenames are recorded in the
    ``_migration`` table so each migration runs at most once (idempotent startup).

    Args:
        settings: Application settings providing the database file path.

    Returns:
        list[str]: Filenames applied during this call, in the order applied
        (empty when the database is already up to date).
    """
    applied: list[str] = []
    async with db(settings) as conn:
        await conn.execute(
            "CREATE TABLE IF NOT EXISTS _migration ("
            " filename TEXT PRIMARY KEY, applied_at TEXT NOT NULL)"
        )
        await conn.commit()
        cursor = await conn.execute("SELECT filename FROM _migration")
        done = {row["filename"] for row in await cursor.fetchall()}
        for path in sorted(_migrations_dir().glob("*.sql")):
            if path.name in done:
                continue
            await conn.executescript(path.read_text(encoding="utf-8"))
            await conn.execute(
                "INSERT INTO _migration (filename, applied_at)"
                " VALUES (?, datetime('now'))",
                (path.name,),
            )
            await conn.commit()
            applied.append(path.name)
    return applied
