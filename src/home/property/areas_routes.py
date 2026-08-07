"""HTTP routes for property areas (User Story 4)."""

from __future__ import annotations

from starlette.requests import Request
from starlette.responses import RedirectResponse, Response

from home import web
from home.config import Settings
from home.db import db
from home.property import areas_service


async def areas(request: Request) -> Response:
    """List areas or create a new one (``GET``/``POST /areas``).

    Args:
        request: The incoming request (authentication enforced by middleware).

    Returns:
        Response: The areas page on GET; a redirect back to ``/areas`` on POST.
    """
    settings: Settings = request.app.state.settings
    async with db(settings) as conn:
        if request.method == "GET":
            active = await areas_service.list_areas(conn)
            everything = await areas_service.list_areas(conn, include_archived=True)
            archived = [row for row in everything if row["archived_at"] is not None]
            return web.render(
                request,
                "property/areas.html",
                {"areas": active, "archived": archived},
            )

        form = await request.form()
        if not web.validate_csrf(request, form):
            return web.render(request, "property/areas.html", {"error": "common.required"}, 403)
        name = str(form.get("name", "")).strip()
        if name:
            active = await areas_service.list_areas(conn, include_archived=True)
            await areas_service.create_area(conn, name, sort_order=len(active))
            await conn.commit()
        return RedirectResponse("/areas", status_code=303)


async def area_update(request: Request) -> Response:
    """Rename an area (``POST /areas/{id}``).

    Args:
        request: The incoming request with the ``id`` path parameter.

    Returns:
        Response: A redirect back to ``/areas``.
    """
    settings: Settings = request.app.state.settings
    area_id = request.path_params["id"]
    form = await request.form()
    if not web.validate_csrf(request, form):
        return web.render(request, "property/areas.html", {"error": "common.required"}, 403)
    name = str(form.get("name", "")).strip()
    if name:
        async with db(settings) as conn:
            await areas_service.update_area(conn, area_id, name)
            await conn.commit()
    return RedirectResponse("/areas", status_code=303)


async def area_archive(request: Request) -> Response:
    """Archive an area (``POST /areas/{id}/archive``).

    Args:
        request: The incoming request with the ``id`` path parameter.

    Returns:
        Response: A redirect back to ``/areas``.
    """
    return await _set_area_archived(request, archived=True)


async def area_unarchive(request: Request) -> Response:
    """Restore an archived area (``POST /areas/{id}/unarchive``).

    Args:
        request: The incoming request with the ``id`` path parameter.

    Returns:
        Response: A redirect back to ``/areas``.
    """
    return await _set_area_archived(request, archived=False)


async def _set_area_archived(request: Request, archived: bool) -> Response:
    """Archive or restore an area after validating CSRF.

    Args:
        request: The incoming request with the ``id`` path parameter.
        archived: True to archive, False to restore.

    Returns:
        Response: A redirect back to ``/areas``, or a 403 render on CSRF failure.
    """
    settings: Settings = request.app.state.settings
    area_id = request.path_params["id"]
    form = await request.form()
    if not web.validate_csrf(request, form):
        return web.render(request, "property/areas.html", {"error": "common.required"}, 403)
    async with db(settings) as conn:
        await areas_service.set_archived(conn, area_id, archived)
        await conn.commit()
    return RedirectResponse("/areas", status_code=303)
