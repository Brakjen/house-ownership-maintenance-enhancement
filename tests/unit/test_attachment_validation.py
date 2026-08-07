"""Unit tests for attachment validation (User Story 6)."""

from __future__ import annotations

from home.attachments import service
from home.config import Settings


def test_validate_accepts_allowed_types(settings: Settings) -> None:
    """Allowed image and PDF uploads within the size limit pass validation."""
    assert service.validate(settings, "image/png", 1000) is None
    assert service.validate(settings, "application/pdf", 1000) is None
    assert service.validate(settings, "image/heic", 1000) is None


def test_validate_rejects_unsupported_type(settings: Settings) -> None:
    """An unsupported content type is rejected."""
    assert service.validate(settings, "text/plain", 1000) == "attach.bad_type"


def test_validate_rejects_too_large(settings: Settings) -> None:
    """A file larger than the maximum is rejected."""
    oversize = settings.max_upload_bytes + 1
    assert service.validate(settings, "image/png", oversize) == "attach.too_large"
