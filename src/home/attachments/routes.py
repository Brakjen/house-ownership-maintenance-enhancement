"""HTTP routes for attachments (User Story 6): upload, download, delete."""

from __future__ import annotations

from starlette.requests import Request
from starlette.responses import (
    FileResponse,
    HTMLResponse,
    PlainTextResponse,
    RedirectResponse,
    Response,
)

from home import web
from home.attachments import service
from home.config import Settings
from home.db import db
from home.i18n import t

OWNER_TYPES = frozenset(
    {"property_profile", "household_member", "property_area", "work_item"}
)


def _owner_redirect(owner_type: str, owner_id: int) -> str:
    """Return the page to redirect to after acting on an owner's attachments.

    Args:
        owner_type: The owning record type.
        owner_id: The owning record id.

    Returns:
        str: The path of the owner's page.
    """
    if owner_type == "household_member":
        return f"/members/{owner_id}"
    if owner_type == "property_area":
        return "/areas"
    if owner_type == "work_item":
        # Slice 1 work items are all maintenance; Slice 2 will branch by kind.
        return f"/maintenance/{owner_id}"
    return "/property"


async def upload(request: Request) -> Response:
    """Upload a file to a record (``POST /{owner_type}/{owner_id}/attachments``).

    Args:
        request: The incoming multipart request with a ``file`` field.

    Returns:
        Response: A redirect to the owner's page on success; 400 on validation
        failure; 403 on CSRF failure; 404 for an unknown owner type.
    """
    settings: Settings = request.app.state.settings
    owner_type = request.path_params["owner_type"]
    owner_id = request.path_params["owner_id"]
    if owner_type not in OWNER_TYPES:
        return PlainTextResponse("Not found", status_code=404)

    form = await request.form()
    if not web.validate_csrf(request, form):
        return HTMLResponse("", status_code=403)
    upload_file = form.get("file")
    if upload_file is None or not hasattr(upload_file, "read"):
        return HTMLResponse(f"<p class='error'>{t('attach.file')}</p>", status_code=400)

    data = await upload_file.read()
    content_type = getattr(upload_file, "content_type", None) or "application/octet-stream"
    error = service.validate(settings, content_type, len(data))
    if error:
        return HTMLResponse(f"<p class='error'>{t(error)}</p>", status_code=400)

    async with db(settings) as conn:
        await service.store(
            conn,
            settings,
            owner_type,
            owner_id,
            getattr(upload_file, "filename", "fil"),
            content_type,
            data,
        )
        await conn.commit()
    return RedirectResponse(_owner_redirect(owner_type, owner_id), status_code=303)


async def download(request: Request) -> Response:
    """Stream a stored attachment (``GET /attachments/{id}``).

    Args:
        request: The incoming request with the ``id`` path parameter.

    Returns:
        Response: The file, or 404 when the attachment does not exist.
    """
    settings: Settings = request.app.state.settings
    attachment_id = request.path_params["id"]
    async with db(settings) as conn:
        row = await service.get(conn, attachment_id)
    if row is None:
        return PlainTextResponse("Not found", status_code=404)
    return FileResponse(
        str(service.file_path(settings, row["storage_key"])),
        media_type=row["content_type"],
        filename=row["original_filename"],
    )


async def delete_attachment(request: Request) -> Response:
    """Delete an attachment (``POST /attachments/{id}/delete``).

    Args:
        request: The incoming request with the ``id`` path parameter.

    Returns:
        Response: A redirect back to the referring page, or 403 on CSRF failure.
    """
    settings: Settings = request.app.state.settings
    attachment_id = request.path_params["id"]
    form = await request.form()
    if not web.validate_csrf(request, form):
        return HTMLResponse("", status_code=403)
    async with db(settings) as conn:
        await service.delete(conn, settings, attachment_id)
        await conn.commit()
    return RedirectResponse(request.headers.get("referer", "/"), status_code=303)
