"""Maintenance service: items, recurring definitions, occurrences, and lifecycle.

The shared ``work_item`` table (``kind = 'maintenance'`` here) backs both one-off
items and generated occurrences (a null ``definition_id`` means one-off). This
module handles
create/read/update, the work lifecycle (start, complete, skip, postpone),
overdue derivation, occurrence generation through the calendar-year horizon, and
the history log. Amounts are NOK stored as integer øre; dates are ISO strings.
"""

from __future__ import annotations

from datetime import UTC, date, datetime, timedelta
from typing import Any

import aiosqlite

from home.maintenance import recurrence

# Work statuses.
UNSCHEDULED = "unscheduled"
PLANNED = "planned"
IN_PROGRESS = "in_progress"
COMPLETED = "completed"
SKIPPED = "skipped"

ACTIVE_STATUSES = (UNSCHEDULED, PLANNED, IN_PROGRESS)
DONE_STATUSES = (COMPLETED, SKIPPED)

# Columns copied from a form/definition into a work row.
WORK_FIELDS = [
    "title",
    "area_id",
    "expected_start_date",
    "duration_amount",
    "duration_unit",
    "priority",
    "estimated_cost_ore",
    "instructions",
    "responsible_member_id",
    "related_equipment",
    "notes",
]

DEFINITION_FIELDS = [
    "title",
    "area_id",
    "interval_kind",
    "interval_n",
    "anchor_date",
    "duration_amount",
    "duration_unit",
    "priority",
    "estimated_cost_ore",
    "instructions",
    "responsible_member_id",
    "related_equipment",
    "notes",
]

# Shared fields a definition pushes down onto its occurrences (everything a work
# row inherits except its own scheduled date).
OCCURRENCE_INHERITED_FIELDS = [
    field for field in WORK_FIELDS if field != "expected_start_date"
]


def _now_iso() -> str:
    """Return the current UTC time as an ISO-8601 string.

    Returns:
        str: The current instant in UTC, ISO-8601.
    """
    return datetime.now(UTC).isoformat()


def nok_to_ore(text: str | None) -> int | None:
    """Parse a NOK amount string into integer øre.

    Accepts a comma or dot decimal separator. Empty or invalid input yields None.

    Args:
        text: The user-entered amount (e.g. "1500", "1500,50").

    Returns:
        int | None: The amount in øre, or None when blank/invalid.
    """
    if text is None:
        return None
    cleaned = str(text).strip().replace(" ", "").replace(",", ".")
    if not cleaned:
        return None
    try:
        return round(float(cleaned) * 100)
    except ValueError:
        return None


def ore_to_nok(ore: int | None) -> str:
    """Format integer øre as a NOK decimal string for display.

    Args:
        ore: The amount in øre, or None.

    Returns:
        str: The amount formatted with two decimals (comma separator), or "".
    """
    if ore is None:
        return ""
    return f"{ore / 100:.2f}".replace(".", ",")


def _duration_days(amount: int | None, unit: str | None) -> int:
    """Convert a duration amount/unit into whole days (day granularity).

    Args:
        amount: The duration amount, or None.
        unit: One of "hours", "days", "weeks", or None.

    Returns:
        int: The duration in days (hours collapse to 0 extra days).
    """
    if not amount:
        return 0
    if unit == "weeks":
        return amount * 7
    if unit == "days":
        return amount
    return 0


def expected_end_date(row: aiosqlite.Row) -> date | None:
    """Return the expected end date (start + duration) for a work row.

    Args:
        row: A work_item row.

    Returns:
        date | None: The expected end date, or None when there is no start date.
    """
    start_text = row["expected_start_date"]
    if not start_text:
        return None
    start = date.fromisoformat(start_text)
    return start + timedelta(days=_duration_days(row["duration_amount"], row["duration_unit"]))


def is_overdue(row: aiosqlite.Row, today: date) -> bool:
    """Return whether a work row is overdue as of ``today`` (derived, not stored).

    Args:
        row: A work_item row.
        today: The reference date.

    Returns:
        bool: True when the row is planned/in-progress and its expected end date
        has passed.
    """
    if row["status"] not in (PLANNED, IN_PROGRESS):
        return False
    end = expected_end_date(row)
    return end is not None and today > end


async def add_history(
    conn: aiosqlite.Connection,
    work_id: int,
    event_type: str,
    old_date: str | None = None,
    new_date: str | None = None,
    detail: str | None = None,
) -> None:
    """Append a history entry for a work row.

    Args:
        conn: An open database connection (caller commits).
        work_id: The work row id.
        event_type: One of created/started/rescheduled/completed/skipped/reopened/edited.
        old_date: Previous date, for reschedules.
        new_date: New date, for reschedules.
        detail: Optional non-sensitive context.

    Returns:
        None
    """
    await conn.execute(
        "INSERT INTO work_history (work_id, event_type, occurred_at,"
        " old_date, new_date, detail) VALUES (?, ?, ?, ?, ?, ?)",
        (work_id, event_type, _now_iso(), old_date, new_date, detail),
    )


# --- Work items and occurrences ------------------------------------------------


async def create_item(conn: aiosqlite.Connection, values: dict[str, Any]) -> int:
    """Create a one-off maintenance item.

    Args:
        conn: An open database connection (caller commits).
        values: Mapping of :data:`WORK_FIELDS` to values (missing keys → NULL).
            ``title`` must be present and non-empty.

    Returns:
        int: The id of the created work row.
    """
    now = _now_iso()
    status = PLANNED if values.get("expected_start_date") else UNSCHEDULED
    columns = ["definition_id", "kind", *WORK_FIELDS, "status", "created_at", "updated_at"]
    marks = ", ".join(["?"] * len(columns))
    payload = [
        None,
        "maintenance",
        *[values.get(field) for field in WORK_FIELDS],
        status,
        now,
        now,
    ]
    cursor = await conn.execute(
        f"INSERT INTO work_item ({', '.join(columns)}) VALUES ({marks})",
        payload,
    )
    work_id = int(cursor.lastrowid)
    await add_history(conn, work_id, "created")
    return work_id


async def get_work(conn: aiosqlite.Connection, work_id: int) -> aiosqlite.Row | None:
    """Fetch a single work row by id.

    Args:
        conn: An open database connection.
        work_id: The work row id.

    Returns:
        aiosqlite.Row | None: The row, or None when not found.
    """
    cursor = await conn.execute("SELECT * FROM work_item WHERE id = ?", (work_id,))
    return await cursor.fetchone()


async def list_work(
    conn: aiosqlite.Connection, include_done: bool = False
) -> list[aiosqlite.Row]:
    """List work rows, active first, ordered by date.

    Args:
        conn: An open database connection.
        include_done: When True, also include completed/skipped rows.

    Returns:
        list[aiosqlite.Row]: Matching work rows.
    """
    query = "SELECT * FROM work_item WHERE kind = 'maintenance'"
    params: tuple[Any, ...] = ()
    if not include_done:
        placeholders = ", ".join("?" for _ in ACTIVE_STATUSES)
        query += f" AND status IN ({placeholders})"
        params = ACTIVE_STATUSES
    query += " ORDER BY (expected_start_date IS NULL), expected_start_date, id"
    cursor = await conn.execute(query, params)
    return list(await cursor.fetchall())


async def list_one_off_items(
    conn: aiosqlite.Connection, include_done: bool = False
) -> list[aiosqlite.Row]:
    """List one-off work rows only (rows without a recurring definition).

    Generated occurrences are excluded; the maintenance overview shows plans and
    one-off tasks, not every individual occurrence.

    Args:
        conn: An open database connection.
        include_done: When True, also include completed/skipped rows.

    Returns:
        list[aiosqlite.Row]: One-off work rows ordered active-first by date.
    """
    query = (
        "SELECT * FROM work_item WHERE kind = 'maintenance' AND definition_id IS NULL"
    )
    params: tuple[Any, ...] = ()
    if not include_done:
        placeholders = ", ".join("?" for _ in ACTIVE_STATUSES)
        query += f" AND status IN ({placeholders})"
        params = ACTIVE_STATUSES
    query += " ORDER BY (expected_start_date IS NULL), expected_start_date, id"
    cursor = await conn.execute(query, params)
    return list(await cursor.fetchall())


async def list_plans(
    conn: aiosqlite.Connection, today: date
) -> list[dict[str, Any]]:
    """Summarize active recurring definitions for the maintenance overview.

    Each plan is returned with its soonest open occurrence date and whether any
    open occurrence is overdue, so the overview can show plans (not every
    occurrence).

    Args:
        conn: An open database connection.
        today: The reference date used to derive overdue status.

    Returns:
        list[dict[str, Any]]: Dicts with ``definition``, ``next_due`` (ISO date
        string or None), and ``overdue`` (bool), ordered by definition title.
    """
    placeholders = ", ".join("?" for _ in ACTIVE_STATUSES)
    plans: list[dict[str, Any]] = []
    for definition in await list_definitions(conn):
        cursor = await conn.execute(
            f"SELECT * FROM work_item WHERE definition_id = ?"
            f" AND status IN ({placeholders})"
            f" ORDER BY (expected_start_date IS NULL), expected_start_date, id",
            (definition["id"], *ACTIVE_STATUSES),
        )
        occurrences = list(await cursor.fetchall())
        next_due = occurrences[0]["expected_start_date"] if occurrences else None
        overdue = any(is_overdue(row, today) for row in occurrences)
        plans.append(
            {"definition": definition, "next_due": next_due, "overdue": overdue}
        )
    return plans


async def list_upcoming(conn: aiosqlite.Connection) -> list[aiosqlite.Row]:
    """List active, dated maintenance work ordered by expected start date.

    Backs the forward-looking "upcoming" view: every active one-off item and
    occurrence that has a date, earliest first (overdue items sort to the top).

    Args:
        conn: An open database connection.

    Returns:
        list[aiosqlite.Row]: Active dated work rows, earliest date first.
    """
    placeholders = ", ".join("?" for _ in ACTIVE_STATUSES)
    cursor = await conn.execute(
        f"SELECT * FROM work_item WHERE kind = 'maintenance'"
        f" AND status IN ({placeholders})"
        f" AND expected_start_date IS NOT NULL"
        f" ORDER BY expected_start_date, id",
        ACTIVE_STATUSES,
    )
    return list(await cursor.fetchall())


async def list_work_in_month(
    conn: aiosqlite.Connection, year: int, month: int
) -> list[aiosqlite.Row]:
    """List maintenance work with a date in the given month (any status).

    Backs the calendar view; completed and skipped work is included so the month
    grid reflects the full record.

    Args:
        conn: An open database connection.
        year: The four-digit year.
        month: The month number (1–12).

    Returns:
        list[aiosqlite.Row]: Work rows dated within the month, earliest first.
    """
    start = date(year, month, 1)
    end = date(year + 1, 1, 1) if month == 12 else date(year, month + 1, 1)
    cursor = await conn.execute(
        "SELECT * FROM work_item WHERE kind = 'maintenance'"
        " AND expected_start_date >= ? AND expected_start_date < ?"
        " ORDER BY expected_start_date, id",
        (start.isoformat(), end.isoformat()),
    )
    return list(await cursor.fetchall())



async def update_work(
    conn: aiosqlite.Connection, work_id: int, values: dict[str, Any]
) -> None:
    """Update the editable fields of a work row.

    If the row is still active and unfinished, its status is recomputed from the
    presence of a start date.

    Args:
        conn: An open database connection (caller commits).
        work_id: The work row id.
        values: Mapping of :data:`WORK_FIELDS` to new values.

    Returns:
        None
    """
    row = await get_work(conn, work_id)
    if row is None:
        return
    assignments = ", ".join(f"{field} = ?" for field in WORK_FIELDS)
    payload = [values.get(field) for field in WORK_FIELDS]
    status_clause = ""
    if row["status"] in (UNSCHEDULED, PLANNED):
        new_status = PLANNED if values.get("expected_start_date") else UNSCHEDULED
        status_clause = ", status = ?"
        payload.append(new_status)
    payload.extend([_now_iso(), work_id])
    await conn.execute(
        f"UPDATE work_item SET {assignments}{status_clause}, updated_at = ?"
        " WHERE id = ?",
        payload,
    )
    await add_history(conn, work_id, "edited")


async def start_work(conn: aiosqlite.Connection, work_id: int) -> None:
    """Mark an active work row as in progress (FR-027).

    Args:
        conn: An open database connection (caller commits).
        work_id: The work row id.

    Returns:
        None
    """
    row = await get_work(conn, work_id)
    if row is None or row["status"] not in (UNSCHEDULED, PLANNED):
        return
    await conn.execute(
        "UPDATE work_item SET status = ?, updated_at = ? WHERE id = ?",
        (IN_PROGRESS, _now_iso(), work_id),
    )
    await add_history(conn, work_id, "started")


async def complete_work(
    conn: aiosqlite.Connection,
    work_id: int,
    completed_at: str,
    actual_cost_ore: int,
    responsible_member_id: int,
    contractor: str | None,
) -> None:
    """Complete a work row, recording the completion details (FR-010..FR-012).

    The caller validates that ``actual_cost_ore`` and ``responsible_member_id``
    are present before calling.

    Args:
        conn: An open database connection (caller commits).
        work_id: The work row id.
        completed_at: The completion date (ISO).
        actual_cost_ore: The actual cost in øre (0 allowed).
        responsible_member_id: The responsible household member id.
        contractor: Optional contractor/business name.

    Returns:
        None
    """
    await conn.execute(
        "UPDATE work_item SET status = ?, completed_at = ?, actual_cost_ore = ?,"
        " responsible_member_id = ?, completed_contractor = ?, updated_at = ?"
        " WHERE id = ?",
        (
            COMPLETED,
            completed_at,
            actual_cost_ore,
            responsible_member_id,
            contractor,
            _now_iso(),
            work_id,
        ),
    )
    await add_history(conn, work_id, "completed")


async def skip_work(conn: aiosqlite.Connection, work_id: int) -> None:
    """Skip a work row, retaining it in history (FR-014, FR-015).

    Args:
        conn: An open database connection (caller commits).
        work_id: The work row id.

    Returns:
        None
    """
    await conn.execute(
        "UPDATE work_item SET status = ?, updated_at = ? WHERE id = ?",
        (SKIPPED, _now_iso(), work_id),
    )
    await add_history(conn, work_id, "skipped")


async def postpone_work(
    conn: aiosqlite.Connection, work_id: int, new_date: str
) -> None:
    """Postpone a work row to a later date, recording the reschedule (FR-019).

    Args:
        conn: An open database connection (caller commits).
        work_id: The work row id.
        new_date: The new expected start date (ISO).

    Returns:
        None
    """
    row = await get_work(conn, work_id)
    if row is None:
        return
    old_date = row["expected_start_date"]
    await conn.execute(
        "UPDATE work_item SET expected_start_date = ?, status = ?, updated_at = ?"
        " WHERE id = ?",
        (new_date, PLANNED, _now_iso(), work_id),
    )
    await add_history(conn, work_id, "rescheduled", old_date=old_date, new_date=new_date)


async def reopen_work(conn: aiosqlite.Connection, work_id: int) -> None:
    """Return a completed/skipped work row to an active status (FR-016).

    Completion details are cleared; the permanent record is preserved in
    ``work_history``. The new status is ``planned`` when the row has a date,
    otherwise ``unscheduled``.

    Args:
        conn: An open database connection (caller commits).
        work_id: The work row id.

    Returns:
        None
    """
    row = await get_work(conn, work_id)
    if row is None or row["status"] not in DONE_STATUSES:
        return
    new_status = PLANNED if row["expected_start_date"] else UNSCHEDULED
    await conn.execute(
        "UPDATE work_item SET status = ?, completed_at = NULL, actual_cost_ore = NULL,"
        " completed_contractor = NULL, updated_at = ? WHERE id = ?",
        (new_status, _now_iso(), work_id),
    )
    await add_history(conn, work_id, "reopened")



async def work_history(
    conn: aiosqlite.Connection, work_id: int
) -> list[aiosqlite.Row]:
    """Return the history entries for a work row, newest first.

    Args:
        conn: An open database connection.
        work_id: The work row id.

    Returns:
        list[aiosqlite.Row]: History rows.
    """
    cursor = await conn.execute(
        "SELECT * FROM work_history WHERE work_id = ? ORDER BY id DESC",
        (work_id,),
    )
    return list(await cursor.fetchall())


# --- Recurring definitions and occurrence generation ---------------------------


async def create_definition(conn: aiosqlite.Connection, values: dict[str, Any]) -> int:
    """Create a recurring maintenance definition.

    Args:
        conn: An open database connection (caller commits).
        values: Mapping of :data:`DEFINITION_FIELDS` to values.

    Returns:
        int: The id of the created definition.
    """
    now = _now_iso()
    columns = [*DEFINITION_FIELDS, "created_at", "updated_at"]
    marks = ", ".join(["?"] * len(columns))
    payload = [*[values.get(field) for field in DEFINITION_FIELDS], now, now]
    cursor = await conn.execute(
        f"INSERT INTO maintenance_definition ({', '.join(columns)}) VALUES ({marks})",
        payload,
    )
    return int(cursor.lastrowid)


async def get_definition(
    conn: aiosqlite.Connection, definition_id: int
) -> aiosqlite.Row | None:
    """Fetch a recurring definition by id.

    Args:
        conn: An open database connection.
        definition_id: The definition id.

    Returns:
        aiosqlite.Row | None: The definition, or None when not found.
    """
    cursor = await conn.execute(
        "SELECT * FROM maintenance_definition WHERE id = ?", (definition_id,)
    )
    return await cursor.fetchone()


async def list_definitions(
    conn: aiosqlite.Connection, include_archived: bool = False
) -> list[aiosqlite.Row]:
    """List recurring definitions ordered by title.

    Args:
        conn: An open database connection.
        include_archived: When True, include archived definitions.

    Returns:
        list[aiosqlite.Row]: Matching definitions.
    """
    query = "SELECT * FROM maintenance_definition"
    if not include_archived:
        query += " WHERE archived_at IS NULL"
    query += " ORDER BY title COLLATE NOCASE"
    cursor = await conn.execute(query)
    return list(await cursor.fetchall())


async def update_definition(
    conn: aiosqlite.Connection, definition_id: int, values: dict[str, Any]
) -> None:
    """Update a recurring definition's fields.

    Args:
        conn: An open database connection (caller commits).
        definition_id: The definition id.
        values: Mapping of :data:`DEFINITION_FIELDS` to new values.

    Returns:
        None
    """
    assignments = ", ".join(f"{field} = ?" for field in DEFINITION_FIELDS)
    payload = [values.get(field) for field in DEFINITION_FIELDS]
    payload.extend([_now_iso(), definition_id])
    await conn.execute(
        f"UPDATE maintenance_definition SET {assignments}, updated_at = ? WHERE id = ?",
        payload,
    )


async def set_definition_archived(
    conn: aiosqlite.Connection, definition_id: int, archived: bool, today: date
) -> None:
    """Archive or reactivate a definition (stop/resume generation).

    Archiving removes future not-done occurrences and retains history; the
    caller should re-materialize after reactivating.

    Args:
        conn: An open database connection (caller commits).
        definition_id: The definition id.
        archived: True to archive, False to reactivate.
        today: The reference date.

    Returns:
        None
    """
    archived_at = _now_iso() if archived else None
    await conn.execute(
        "UPDATE maintenance_definition SET archived_at = ?, updated_at = ? WHERE id = ?",
        (archived_at, _now_iso(), definition_id),
    )
    if archived:
        await _delete_future_open_occurrences(conn, definition_id, today)


async def _delete_future_open_occurrences(
    conn: aiosqlite.Connection, definition_id: int, today: date
) -> None:
    """Delete a definition's future, not-yet-done occurrences and their history.

    The occurrences' ``work_history`` rows are removed first to satisfy the
    foreign key; only these regenerated-away, never-acted-on occurrences are
    affected (completed/skipped occurrences and their history are untouched).

    Args:
        conn: An open database connection (caller commits).
        definition_id: The definition id.
        today: The reference date; occurrences on/after today are removed.

    Returns:
        None
    """
    placeholders = ", ".join("?" for _ in ACTIVE_STATUSES)
    where = (
        f"definition_id = ? AND status IN ({placeholders})"
        f" AND (expected_start_date IS NULL OR expected_start_date >= ?)"
    )
    params = (definition_id, *ACTIVE_STATUSES, today.isoformat())
    await conn.execute(
        f"DELETE FROM work_history WHERE work_id IN"
        f" (SELECT id FROM work_item WHERE {where})",
        params,
    )
    await conn.execute(f"DELETE FROM work_item WHERE {where}", params)



async def ensure_occurrences(conn: aiosqlite.Connection, today: date) -> int:
    """Materialize missing occurrences for all active definitions through the horizon.

    For each active definition, generates any anchored date in ``[today, horizon]``
    that does not already have an occurrence, copying the definition's defaults.

    Args:
        conn: An open database connection (caller commits).
        today: The reference date.

    Returns:
        int: The number of occurrences created.
    """
    created = 0
    end = recurrence.horizon(today)
    for definition in await list_definitions(conn):
        created += await _materialize(conn, definition, today, end)
    return created


async def _materialize(
    conn: aiosqlite.Connection, definition: aiosqlite.Row, window_start: date, window_end: date
) -> int:
    """Create any missing occurrences of one definition within a window.

    Args:
        conn: An open database connection (caller commits).
        definition: The definition row.
        window_start: Earliest date to materialize (inclusive).
        window_end: Latest date to materialize (inclusive).

    Returns:
        int: The number of occurrences created.
    """
    cursor = await conn.execute(
        "SELECT expected_start_date FROM work_item WHERE definition_id = ?",
        (definition["id"],),
    )
    existing = {row["expected_start_date"] for row in await cursor.fetchall()}
    wanted = recurrence.occurrence_dates(
        date.fromisoformat(definition["anchor_date"]),
        definition["interval_kind"],
        definition["interval_n"],
        window_start,
        window_end,
    )
    now = _now_iso()
    created = 0
    for occurrence_date in wanted:
        iso = occurrence_date.isoformat()
        if iso in existing:
            continue
        columns = ["definition_id", "kind", *WORK_FIELDS, "status", "created_at", "updated_at"]
        marks = ", ".join(["?"] * len(columns))
        payload = [
            definition["id"],
            "maintenance",
            definition["title"],
            definition["area_id"],
            iso,
            definition["duration_amount"],
            definition["duration_unit"],
            definition["priority"],
            definition["estimated_cost_ore"],
            definition["instructions"],
            definition["responsible_member_id"],
            definition["related_equipment"],
            definition["notes"],
            PLANNED,
            now,
            now,
        ]
        work_cursor = await conn.execute(
            f"INSERT INTO work_item ({', '.join(columns)}) VALUES ({marks})",
            payload,
        )
        await add_history(conn, int(work_cursor.lastrowid), "created")
        created += 1
    return created


async def regenerate_future_occurrences(
    conn: aiosqlite.Connection, definition_id: int, today: date
) -> None:
    """Rebuild a definition's future occurrences after an interval change (FR-022).

    Deletes future not-done occurrences and re-materializes from the current
    definition through the horizon; completed/skipped occurrences are untouched.

    Args:
        conn: An open database connection (caller commits).
        definition_id: The definition id.
        today: The reference date.

    Returns:
        None
    """
    await _delete_future_open_occurrences(conn, definition_id, today)
    definition = await get_definition(conn, definition_id)
    if definition is not None and definition["archived_at"] is None:
        await _materialize(conn, definition, today, recurrence.horizon(today))


async def propagate_to_occurrences(
    conn: aiosqlite.Connection, definition_id: int, today: date
) -> None:
    """Push a definition's shared field values onto its future open occurrences.

    Applied after a details-only edit (no cadence change): every not-done
    occurrence on or after ``today`` inherits the definition's current title,
    area, duration, priority, cost, instructions, responsible member, equipment,
    and notes. Their scheduled dates and past/done occurrences are left intact.

    Args:
        conn: An open database connection (caller commits).
        definition_id: The definition id.
        today: The reference date; occurrences on/after it are updated.

    Returns:
        None
    """
    definition = await get_definition(conn, definition_id)
    if definition is None:
        return
    assignments = ", ".join(f"{field} = ?" for field in OCCURRENCE_INHERITED_FIELDS)
    placeholders = ", ".join("?" for _ in ACTIVE_STATUSES)
    payload: list[Any] = [definition[field] for field in OCCURRENCE_INHERITED_FIELDS]
    payload.append(_now_iso())
    payload.append(definition_id)
    payload.extend(ACTIVE_STATUSES)
    payload.append(today.isoformat())
    await conn.execute(
        f"UPDATE work_item SET {assignments}, updated_at = ?"
        f" WHERE definition_id = ? AND status IN ({placeholders})"
        f" AND (expected_start_date IS NULL OR expected_start_date >= ?)",
        payload,
    )
