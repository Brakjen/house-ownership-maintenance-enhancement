"""Application configuration loaded from environment variables.

All tunable values (paths, security parameters, upload limits) are read from the
environment with safe local-development defaults so the app runs out of the box
while remaining configurable in production.
"""

from __future__ import annotations

import os
from dataclasses import dataclass

ALLOWED_CONTENT_TYPES: frozenset[str] = frozenset(
    {
        "image/jpeg",
        "image/png",
        "image/heic",
        "image/webp",
        "application/pdf",
    }
)
"""Content types accepted for attachments (images + PDF), per FR-018."""


@dataclass(frozen=True)
class Settings:
    """Immutable application settings.

    Attributes:
        db_path: Filesystem path to the SQLite database file.
        session_secret: Secret used to sign session and CSRF cookies.
        idle_minutes: Minutes of inactivity after which a session expires (FR-029).
        attachments_dir: Local directory used by the filesystem storage backend.
        max_upload_bytes: Maximum accepted size for a single attachment (FR-018).
        allowed_content_types: Set of accepted attachment content types.
        password_min_length: Minimum allowed password length.
        lockout_threshold: Consecutive failed sign-ins before the account locks.
        lockout_minutes: Duration of a lockout once triggered.
        recovery_code_length: Number of characters in a generated recovery code.
        secure_cookies: Whether cookies are marked Secure (HTTPS-only).
        debug: Whether the app runs in development mode.
    """

    db_path: str
    session_secret: str
    idle_minutes: int
    attachments_dir: str
    max_upload_bytes: int
    allowed_content_types: frozenset[str]
    password_min_length: int
    lockout_threshold: int
    lockout_minutes: int
    recovery_code_length: int
    secure_cookies: bool
    debug: bool


def _env_bool(name: str, default: bool) -> bool:
    """Read a boolean-valued environment variable.

    Args:
        name: The environment variable name.
        default: Value to use when the variable is unset.

    Returns:
        bool: True when the variable equals "1", "true", or "yes" (case-insensitive);
        False for other explicit values; the default when unset.
    """
    raw = os.environ.get(name)
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes"}


def load_settings() -> Settings:
    """Build a :class:`Settings` instance from the current environment.

    Local-development defaults are applied for any variable that is not set, so the
    application is runnable without configuration. In production, override at least
    ``HOME_SESSION_SECRET`` and enable secure cookies.

    Returns:
        Settings: The resolved, immutable application settings.
    """
    debug = _env_bool("HOME_DEBUG", True)
    return Settings(
        db_path=os.environ.get("HOME_DB_PATH", "data/home.db"),
        session_secret=os.environ.get(
            "HOME_SESSION_SECRET", "dev-insecure-secret-change-me"
        ),
        idle_minutes=int(os.environ.get("HOME_SESSION_IDLE_MINUTES", "45")),
        attachments_dir=os.environ.get("HOME_ATTACHMENTS_DIR", "data/attachments"),
        max_upload_bytes=int(
            os.environ.get("HOME_MAX_UPLOAD_BYTES", str(25 * 1024 * 1024))
        ),
        allowed_content_types=ALLOWED_CONTENT_TYPES,
        password_min_length=int(os.environ.get("HOME_PASSWORD_MIN_LENGTH", "12")),
        lockout_threshold=int(os.environ.get("HOME_LOCKOUT_THRESHOLD", "10")),
        lockout_minutes=int(os.environ.get("HOME_LOCKOUT_MINUTES", "15")),
        recovery_code_length=int(os.environ.get("HOME_RECOVERY_CODE_LENGTH", "24")),
        secure_cookies=_env_bool("HOME_SECURE_COOKIES", not debug),
        debug=debug,
    )
