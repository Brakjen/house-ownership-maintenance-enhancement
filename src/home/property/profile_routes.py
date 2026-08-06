"""HTTP routes for the property profile (User Story 2)."""

from __future__ import annotations

from typing import Any

from starlette.requests import Request
from starlette.responses import Response

from home import web
from home.attachments import service as attachments_service
from home.config import Settings
from home.db import db
from home.property import profile_service

FORM_FIELDS: list[tuple[str, str]] = [
    ("description", "textarea"),
    ("address", "text"),
    ("house_type", "text"),
    ("construction_year", "number"),
    ("construction_methods", "textarea"),
    ("construction_materials", "textarea"),
    ("roof", "textarea"),
    ("foundation_drainage", "textarea"),
    ("exterior", "textarea"),
    ("heating", "textarea"),
    ("electrical", "textarea"),
    ("plumbing", "textarea"),
    ("ventilation", "textarea"),
    ("renovations", "textarea"),
    ("known_problems", "textarea"),
    ("notes", "textarea"),
]
"""Ordered form fields with their input kind for template rendering."""


def _build_fields(profile: Any) -> list[dict[str, Any]]:
    """Assemble template field descriptors from a profile row.

    Args:
        profile: The profile row (mapping-like) or None when not yet created.

    Returns:
        list[dict[str, Any]]: One descriptor per field with ``name``, ``kind``,
        ``label`` (i18n key), and current ``value``.
    """
    fields: list[dict[str, Any]] = []
    for name, kind in FORM_FIELDS:
        value: Any = ""
        if profile is not None and profile[name] is not None:
            value = profile[name]
        fields.append(
            {"name": name, "kind": kind, "label": f"profile.{name}", "value": value}
        )
    return fields


async def profile(request: Request) -> Response:
    """View or update the single property profile (``GET``/``POST /property``).

    Args:
        request: The incoming request (authentication enforced by middleware).

    Returns:
        Response: The profile form, re-rendered with a saved notice after a
        successful update, including the profile's attachments.
    """
    settings: Settings = request.app.state.settings
    context: dict[str, Any] = {"owner_type": "property_profile", "owner_id": 1}
    status = 200
    async with db(settings) as conn:
        if request.method == "POST":
            form = await request.form()
            if not web.validate_csrf(request, form):
                context["error"] = "common.required"
                status = 403
            else:
                values: dict[str, str | int | None] = {}
                for name in profile_service.TEXT_FIELDS:
                    raw = str(form.get(name, "")).strip()
                    values[name] = raw or None
                year_raw = str(form.get("construction_year", "")).strip()
                values["construction_year"] = int(year_raw) if year_raw.isdigit() else None
                await profile_service.upsert_profile(conn, values)
                await conn.commit()
                context["notice"] = "profile.saved"
        current = await profile_service.get_profile(conn)
        context["fields"] = _build_fields(current)
        context["attachments"] = await attachments_service.list_for_owner(
            conn, "property_profile", 1
        )
    return web.render(request, "property/profile.html", context, status)
