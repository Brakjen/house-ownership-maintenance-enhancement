"""HTTP routes for the maintenance domain (Slice 1).

Covers the maintenance list, one-off items, the work lifecycle (start, complete,
skip, postpone), and recurring definitions with occurrence generation. All routes
sit behind the existing auth gate; POSTs validate CSRF.
"""

from __future__ import annotations

import calendar as calmod
from datetime import date
from typing import Any

from starlette.requests import Request
from starlette.responses import RedirectResponse, Response

from home import web
from home.attachments import service as attachments_service
from home.config import Settings
from home.db import db
from home.household import service as household_service
from home.maintenance import service
from home.property import areas_service


def _int_or_none(value: Any) -> int | None:
    """Parse a form value into a positive int, or None when blank/invalid.

    Args:
        value: The raw form value.

    Returns:
        int | None: The parsed integer, or None.
    """
    text = str(value or "").strip()
    return int(text) if text.isdigit() else None


def _str_or_none(value: Any) -> str | None:
    """Return a stripped string, or None when blank.

    Args:
        value: The raw form value.

    Returns:
        str | None: The trimmed string, or None.
    """
    text = str(value if value is not None else "").strip()
    return text or None


def _work_values(form: Any) -> dict[str, Any]:
    """Extract work_item field values from a submitted form.

    Args:
        form: The parsed form mapping.

    Returns:
        dict[str, Any]: Values keyed by :data:`home.maintenance.service.WORK_FIELDS`.
    """
    return {
        "title": _str_or_none(form.get("title")),
        "area_id": _int_or_none(form.get("area_id")),
        "expected_start_date": _str_or_none(form.get("expected_start_date")),
        "duration_amount": _int_or_none(form.get("duration_amount")),
        "duration_unit": _str_or_none(form.get("duration_unit")),
        "priority": _str_or_none(form.get("priority")),
        "estimated_cost_ore": service.nok_to_ore(form.get("estimated_cost")),
        "instructions": _str_or_none(form.get("instructions")),
        "responsible_member_id": _int_or_none(form.get("responsible_member_id")),
        "related_equipment": _str_or_none(form.get("related_equipment")),
        "notes": _str_or_none(form.get("notes")),
    }


def _definition_values(form: Any) -> dict[str, Any]:
    """Extract maintenance_definition field values from a submitted form.

    Args:
        form: The parsed form mapping.

    Returns:
        dict[str, Any]: Values keyed by
        :data:`home.maintenance.service.DEFINITION_FIELDS`.
    """
    return {
        "title": _str_or_none(form.get("title")),
        "area_id": _int_or_none(form.get("area_id")),
        "interval_kind": _str_or_none(form.get("interval_kind")),
        "interval_n": _int_or_none(form.get("interval_n")),
        "anchor_date": _str_or_none(form.get("anchor_date")),
        "duration_amount": _int_or_none(form.get("duration_amount")),
        "duration_unit": _str_or_none(form.get("duration_unit")),
        "priority": _str_or_none(form.get("priority")),
        "estimated_cost_ore": service.nok_to_ore(form.get("estimated_cost")),
        "instructions": _str_or_none(form.get("instructions")),
        "responsible_member_id": _int_or_none(form.get("responsible_member_id")),
        "related_equipment": _str_or_none(form.get("related_equipment")),
        "notes": _str_or_none(form.get("notes")),
    }


async def _form_context(conn: Any) -> dict[str, Any]:
    """Load the dropdown data (areas, members) used by maintenance forms.

    Args:
        conn: An open database connection.

    Returns:
        dict[str, Any]: ``areas`` and ``members`` lists for select inputs.
    """
    return {
        "areas": await areas_service.list_areas(conn),
        "members": await household_service.list_members(conn),
    }


async def maintenance(request: Request) -> Response:
    """List maintenance or create a one-off item (``GET``/``POST /maintenance``).

    On GET, tops up occurrences through the horizon and lists active work with
    overdue highlighted and the recurring definitions.

    Args:
        request: The incoming request.

    Returns:
        Response: The maintenance list, or a redirect after creating an item.
    """
    settings: Settings = request.app.state.settings
    today = date.today()
    async with db(settings) as conn:
        if request.method == "POST":
            form = await request.form()
            if not web.validate_csrf(request, form):
                context = await _form_context(conn)
                return web.render(
                    request, "maintenance/item_form.html",
                    {**context, "item": None, "error": "common.required"}, 403,
                )
            values = _work_values(form)
            if not values["title"]:
                context = await _form_context(conn)
                return web.render(
                    request, "maintenance/item_form.html",
                    {**context, "item": None, "error": "maint.error_title"}, 400,
                )
            await service.create_item(conn, values)
            await conn.commit()
            return RedirectResponse("/maintenance", status_code=303)

        await service.ensure_occurrences(conn, today)
        await conn.commit()
        items = await service.list_one_off_items(conn)
        plans = await service.list_plans(conn, today)
        overdue_ids = {row["id"] for row in items if service.is_overdue(row, today)}
    return web.render(
        request,
        "maintenance/list.html",
        {"items": items, "plans": plans, "overdue_ids": overdue_ids},
    )


async def upcoming(request: Request) -> Response:
    """Show the forward-looking upcoming list (``GET /maintenance/upcoming``).

    Tops up occurrences through the horizon, then lists every active dated item
    and occurrence ordered by expected start date with overdue highlighted.

    Args:
        request: The incoming request.

    Returns:
        Response: The rendered upcoming view.
    """
    settings: Settings = request.app.state.settings
    today = date.today()
    async with db(settings) as conn:
        await service.ensure_occurrences(conn, today)
        await conn.commit()
        items = await service.list_upcoming(conn)
        overdue_ids = {row["id"] for row in items if service.is_overdue(row, today)}
    return web.render(
        request,
        "maintenance/upcoming.html",
        {"items": items, "overdue_ids": overdue_ids},
    )


async def calendar_view(request: Request) -> Response:
    """Show a month calendar of maintenance (``GET /maintenance/calendar``).

    Reads optional ``year``/``month`` query parameters (defaulting to the current
    month), tops up occurrences, and lays dated work onto a Monday-first month
    grid with prev/next navigation.

    Args:
        request: The incoming request with optional ``year``/``month`` queries.

    Returns:
        Response: The rendered calendar view.
    """
    settings: Settings = request.app.state.settings
    today = date.today()
    try:
        year = int(request.query_params.get("year", today.year))
        month = int(request.query_params.get("month", today.month))
    except (TypeError, ValueError):
        year, month = today.year, today.month
    if not 1 <= month <= 12:
        year, month = today.year, today.month
    async with db(settings) as conn:
        await service.ensure_occurrences(conn, today)
        await conn.commit()
        items = await service.list_work_in_month(conn, year, month)
        overdue_ids = {row["id"] for row in items if service.is_overdue(row, today)}
    by_day: dict[int, list[Any]] = {}
    for item in items:
        day = date.fromisoformat(item["expected_start_date"]).day
        by_day.setdefault(day, []).append(item)
    weeks = [
        [
            {"day": day or None, "items": by_day.get(day, []) if day else []}
            for day in week
        ]
        for week in calmod.Calendar(firstweekday=0).monthdayscalendar(year, month)
    ]
    prev_year, prev_month = (year - 1, 12) if month == 1 else (year, month - 1)
    next_year, next_month = (year + 1, 1) if month == 12 else (year, month + 1)
    return web.render(
        request,
        "maintenance/calendar.html",
        {
            "year": year,
            "month": month,
            "weeks": weeks,
            "overdue_ids": overdue_ids,
            "prev_year": prev_year,
            "prev_month": prev_month,
            "next_year": next_year,
            "next_month": next_month,
            "today_iso": today.isoformat(),
        },
    )


async def item_new(request: Request) -> Response:
    """Show the new one-off item form (``GET /maintenance/new``).

    Args:
        request: The incoming request.

    Returns:
        Response: The empty item form.
    """
    settings: Settings = request.app.state.settings
    async with db(settings) as conn:
        context = await _form_context(conn)
    return web.render(request, "maintenance/item_form.html", {**context, "item": None})


async def item_detail(request: Request) -> Response:
    """View/edit a work item or occurrence (``GET``/``POST /maintenance/{id}``).

    Args:
        request: The incoming request with the ``id`` path parameter.

    Returns:
        Response: The item form with actions/history, or a redirect after update.
    """
    settings: Settings = request.app.state.settings
    work_id = request.path_params["id"]
    today = date.today()
    async with db(settings) as conn:
        if request.method == "POST":
            form = await request.form()
            item = await service.get_work(conn, work_id)
            if not web.validate_csrf(request, form):
                context = await _form_context(conn)
                return web.render(
                    request, "maintenance/item_form.html",
                    {**context, "item": item, "error": "common.required"}, 403,
                )
            values = _work_values(form)
            if not values["title"]:
                context = await _form_context(conn)
                return web.render(
                    request, "maintenance/item_form.html",
                    {**context, "item": item, "error": "maint.error_title"}, 400,
                )
            await service.update_work(conn, work_id, values)
            await conn.commit()
            return RedirectResponse(f"/maintenance/{work_id}", status_code=303)

        item = await service.get_work(conn, work_id)
        if item is None:
            return RedirectResponse("/maintenance", status_code=303)
        context = await _form_context(conn)
        history = await service.work_history(conn, work_id)
        attachments = await attachments_service.list_for_owner(
            conn, "work_item", work_id
        )
    return web.render(
        request,
        "maintenance/item_form.html",
        {
            **context,
            "item": item,
            "history": history,
            "attachments": attachments,
            "owner_type": "work_item",
            "owner_id": work_id,
            "overdue": service.is_overdue(item, today),
        },
    )


async def work_start(request: Request) -> Response:
    """Mark a work item/occurrence as started (``POST /maintenance/{id}/start``).

    Args:
        request: The incoming request with the ``id`` path parameter.

    Returns:
        Response: A redirect to the item.
    """
    return await _simple_action(request, "start")


async def work_skip(request: Request) -> Response:
    """Skip a work item/occurrence (``POST /maintenance/{id}/skip``).

    Args:
        request: The incoming request with the ``id`` path parameter.

    Returns:
        Response: A redirect to the item.
    """
    return await _simple_action(request, "skip")


async def work_reopen(request: Request) -> Response:
    """Reopen a completed/skipped item (``POST /maintenance/{id}/reopen``).

    Args:
        request: The incoming request with the ``id`` path parameter.

    Returns:
        Response: A redirect to the item.
    """
    return await _simple_action(request, "reopen")


async def _simple_action(request: Request, action: str) -> Response:
    """Run a CSRF-checked start/skip/reopen action and redirect to the item.

    Args:
        request: The incoming request with the ``id`` path parameter.
        action: One of ``"start"``, ``"skip"``, or ``"reopen"``.

    Returns:
        Response: A redirect to the item, or 403 on CSRF failure.
    """
    settings: Settings = request.app.state.settings
    work_id = request.path_params["id"]
    form = await request.form()
    if not web.validate_csrf(request, form):
        return web.render(request, "maintenance/list.html", {"error": "common.required"}, 403)
    async with db(settings) as conn:
        if action == "start":
            await service.start_work(conn, work_id)
        elif action == "reopen":
            await service.reopen_work(conn, work_id)
        else:
            await service.skip_work(conn, work_id)
        await conn.commit()
    return RedirectResponse(f"/maintenance/{work_id}", status_code=303)


async def work_complete(request: Request) -> Response:
    """Complete a work item/occurrence (``POST /maintenance/{id}/complete``).

    Args:
        request: The incoming request with the ``id`` path parameter.

    Returns:
        Response: A redirect to the item, or a re-rendered form with an error.
    """
    settings: Settings = request.app.state.settings
    work_id = request.path_params["id"]
    today = date.today()
    form = await request.form()
    async with db(settings) as conn:
        item = await service.get_work(conn, work_id)
        if item is None:
            return RedirectResponse("/maintenance", status_code=303)
        if not web.validate_csrf(request, form):
            context = await _form_context(conn)
            return web.render(
                request, "maintenance/item_form.html",
                {**context, "item": item, "error": "common.required",
                 "owner_type": "work_item", "owner_id": work_id}, 403,
            )
        actual_cost_ore = service.nok_to_ore(form.get("actual_cost"))
        responsible = _int_or_none(form.get("responsible_member_id"))
        error = None
        if actual_cost_ore is None:
            error = "maint.error_cost"
        elif responsible is None:
            error = "maint.error_responsible"
        if error:
            context = await _form_context(conn)
            history = await service.work_history(conn, work_id)
            return web.render(
                request, "maintenance/item_form.html",
                {**context, "item": item, "error": error, "history": history,
                 "owner_type": "work_item", "owner_id": work_id,
                 "overdue": service.is_overdue(item, today)}, 400,
            )
        completed_at = _str_or_none(form.get("completed_at")) or today.isoformat()
        contractor = _str_or_none(form.get("completed_contractor"))
        await service.complete_work(
            conn, work_id, completed_at, actual_cost_ore, responsible, contractor
        )
        await conn.commit()
    return RedirectResponse(f"/maintenance/{work_id}", status_code=303)


async def work_postpone(request: Request) -> Response:
    """Postpone a work item/occurrence (``POST /maintenance/{id}/postpone``).

    Args:
        request: The incoming request with the ``id`` path parameter.

    Returns:
        Response: A redirect to the item.
    """
    settings: Settings = request.app.state.settings
    work_id = request.path_params["id"]
    form = await request.form()
    if not web.validate_csrf(request, form):
        return web.render(request, "maintenance/list.html", {"error": "common.required"}, 403)
    new_date = _str_or_none(form.get("new_date"))
    if new_date:
        async with db(settings) as conn:
            await service.postpone_work(conn, work_id, new_date)
            await conn.commit()
    return RedirectResponse(f"/maintenance/{work_id}", status_code=303)


async def recurring_new(request: Request) -> Response:
    """Show the new recurring-definition form (``GET /maintenance/recurring/new``).

    Args:
        request: The incoming request.

    Returns:
        Response: The empty definition form.
    """
    settings: Settings = request.app.state.settings
    async with db(settings) as conn:
        context = await _form_context(conn)
    return web.render(
        request, "maintenance/definition_form.html", {**context, "definition": None}
    )


async def recurring_create(request: Request) -> Response:
    """Create a recurring definition (``POST /maintenance/recurring``).

    Args:
        request: The incoming request.

    Returns:
        Response: A redirect to the maintenance list, or the form with an error.
    """
    settings: Settings = request.app.state.settings
    today = date.today()
    form = await request.form()
    async with db(settings) as conn:
        if not web.validate_csrf(request, form):
            context = await _form_context(conn)
            return web.render(
                request, "maintenance/definition_form.html",
                {**context, "definition": None, "error": "common.required"}, 403,
            )
        values = _definition_values(form)
        if not values["title"] or not values["anchor_date"] or not values["interval_kind"]:
            context = await _form_context(conn)
            return web.render(
                request, "maintenance/definition_form.html",
                {**context, "definition": None, "error": "maint.error_title"}, 400,
            )
        await service.create_definition(conn, values)
        await service.ensure_occurrences(conn, today)
        await conn.commit()
    return RedirectResponse("/maintenance", status_code=303)


async def recurring_detail(request: Request) -> Response:
    """View/edit a recurring definition (``GET``/``POST /maintenance/recurring/{id}``).

    On update, if the interval or anchor changed, future not-done occurrences are
    regenerated; otherwise per-occurrence edits are preserved.

    Args:
        request: The incoming request with the ``id`` path parameter.

    Returns:
        Response: The definition form, or a redirect after update.
    """
    settings: Settings = request.app.state.settings
    definition_id = request.path_params["id"]
    today = date.today()
    async with db(settings) as conn:
        definition = await service.get_definition(conn, definition_id)
        if request.method == "GET":
            if definition is None:
                return RedirectResponse("/maintenance", status_code=303)
            context = await _form_context(conn)
            return web.render(
                request, "maintenance/definition_form.html",
                {**context, "definition": definition},
            )
        form = await request.form()
        if not web.validate_csrf(request, form):
            context = await _form_context(conn)
            return web.render(
                request, "maintenance/definition_form.html",
                {**context, "definition": definition, "error": "common.required"}, 403,
            )
        values = _definition_values(form)
        if not values["title"] or not values["anchor_date"] or not values["interval_kind"]:
            context = await _form_context(conn)
            return web.render(
                request, "maintenance/definition_form.html",
                {**context, "definition": definition, "error": "maint.error_title"}, 400,
            )
        cadence_changed = definition is not None and (
            values["interval_kind"] != definition["interval_kind"]
            or values["interval_n"] != definition["interval_n"]
            or values["anchor_date"] != definition["anchor_date"]
        )
        await service.update_definition(conn, definition_id, values)
        if cadence_changed:
            await service.regenerate_future_occurrences(conn, definition_id, today)
        else:
            await service.propagate_to_occurrences(conn, definition_id, today)
        await conn.commit()
    return RedirectResponse("/maintenance", status_code=303)


async def recurring_archive(request: Request) -> Response:
    """Archive a definition, stopping generation (``POST .../{id}/archive``).

    Args:
        request: The incoming request with the ``id`` path parameter.

    Returns:
        Response: A redirect to the maintenance list.
    """
    return await _set_definition_archived(request, archived=True)


async def recurring_unarchive(request: Request) -> Response:
    """Reactivate a definition and re-materialize (``POST .../{id}/unarchive``).

    Args:
        request: The incoming request with the ``id`` path parameter.

    Returns:
        Response: A redirect to the maintenance list.
    """
    return await _set_definition_archived(request, archived=False)


async def _set_definition_archived(request: Request, archived: bool) -> Response:
    """Archive/reactivate a definition after validating CSRF.

    Args:
        request: The incoming request with the ``id`` path parameter.
        archived: True to archive, False to reactivate.

    Returns:
        Response: A redirect to the maintenance list, or 403 on CSRF failure.
    """
    settings: Settings = request.app.state.settings
    definition_id = request.path_params["id"]
    today = date.today()
    form = await request.form()
    if not web.validate_csrf(request, form):
        return web.render(request, "maintenance/list.html", {"error": "common.required"}, 403)
    async with db(settings) as conn:
        await service.set_definition_archived(conn, definition_id, archived, today)
        if not archived:
            await service.ensure_occurrences(conn, today)
        await conn.commit()
    return RedirectResponse("/maintenance", status_code=303)
