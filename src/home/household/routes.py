"""HTTP routes for household members (User Story 3)."""

from __future__ import annotations

from starlette.requests import Request
from starlette.responses import RedirectResponse, Response

from home import web
from home.attachments import service as attachments_service
from home.config import Settings
from home.db import db
from home.household import service


async def members(request: Request) -> Response:
    """List members or create a new one (``GET``/``POST /members``).

    Args:
        request: The incoming request (authentication enforced by middleware).

    Returns:
        Response: The members page on GET; a redirect to ``/members`` on POST.
    """
    settings: Settings = request.app.state.settings
    async with db(settings) as conn:
        if request.method == "GET":
            active = await service.list_members(conn)
            everything = await service.list_members(conn, include_archived=True)
            archived = [row for row in everything if row["archived_at"] is not None]
            return web.render(
                request, "household/members.html", {"members": active, "archived": archived}
            )

        form = await request.form()
        if not web.validate_csrf(request, form):
            return web.render(request, "household/member_form.html", {"error": "common.required"}, 403)
        name = str(form.get("name", "")).strip()
        if not name:
            return web.render(
                request, "household/member_form.html", {"error": "error.name_required"}, 400
            )
        relation = str(form.get("relation", "")).strip() or None
        notes = str(form.get("notes", "")).strip() or None
        await service.create_member(conn, name, relation, notes)
        await conn.commit()
        return RedirectResponse("/members", status_code=303)


async def member_new(request: Request) -> Response:
    """Show the new-member form (``GET /members/new``).

    Args:
        request: The incoming request.

    Returns:
        Response: The empty member form.
    """
    return web.render(request, "household/member_form.html", {"member": None})


async def member_detail(request: Request) -> Response:
    """Edit or update a member (``GET``/``POST /members/{id}``).

    Args:
        request: The incoming request with the ``id`` path parameter.

    Returns:
        Response: The edit form on GET; a redirect to ``/members`` on POST.
    """
    settings: Settings = request.app.state.settings
    member_id = request.path_params["id"]
    async with db(settings) as conn:
        if request.method == "GET":
            member = await service.get_member(conn, member_id)
            attachments = (
                await attachments_service.list_for_owner(
                    conn, "household_member", member_id
                )
                if member is not None
                else []
            )
            return web.render(
                request,
                "household/member_form.html",
                {
                    "member": member,
                    "owner_type": "household_member",
                    "owner_id": member_id,
                    "attachments": attachments,
                },
            )

        form = await request.form()
        if not web.validate_csrf(request, form):
            member = await service.get_member(conn, member_id)
            return web.render(
                request, "household/member_form.html", {"member": member, "error": "common.required"}, 403
            )
        name = str(form.get("name", "")).strip()
        if not name:
            member = await service.get_member(conn, member_id)
            return web.render(
                request, "household/member_form.html", {"member": member, "error": "error.name_required"}, 400
            )
        relation = str(form.get("relation", "")).strip() or None
        notes = str(form.get("notes", "")).strip() or None
        await service.update_member(conn, member_id, name, relation, notes)
        await conn.commit()
        return RedirectResponse("/members", status_code=303)


async def member_archive(request: Request) -> Response:
    """Archive a member (``POST /members/{id}/archive``).

    Args:
        request: The incoming request with the ``id`` path parameter.

    Returns:
        Response: A redirect back to ``/members``.
    """
    return await _set_member_archived(request, archived=True)


async def member_unarchive(request: Request) -> Response:
    """Restore an archived member (``POST /members/{id}/unarchive``).

    Args:
        request: The incoming request with the ``id`` path parameter.

    Returns:
        Response: A redirect back to ``/members``.
    """
    return await _set_member_archived(request, archived=False)


async def _set_member_archived(request: Request, archived: bool) -> Response:
    """Archive or restore a member after validating CSRF.

    Args:
        request: The incoming request with the ``id`` path parameter.
        archived: True to archive, False to restore.

    Returns:
        Response: A redirect back to ``/members``, or a 403 render on CSRF failure.
    """
    settings: Settings = request.app.state.settings
    member_id = request.path_params["id"]
    form = await request.form()
    if not web.validate_csrf(request, form):
        return web.render(request, "household/members.html", {"error": "common.required"}, 403)
    async with db(settings) as conn:
        await service.set_archived(conn, member_id, archived)
        await conn.commit()
    return RedirectResponse("/members", status_code=303)
