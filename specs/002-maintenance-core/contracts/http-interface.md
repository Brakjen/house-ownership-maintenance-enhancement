# HTTP Interface Contract: Maintenance Core

Server-rendered routes for the maintenance domain. All require an active session
(existing auth gate) and, for POSTs, a valid CSRF token. All text is Nynorsk.
Invalid input re-renders the form (HTTP 400) with a clear message and preserved
values; successful mutations redirect (303) to the relevant list/detail page.

## Maintenance list and one-off items

### `GET /maintenance`
- **Purpose**: main maintenance view — active items and occurrences with overdue highlighted, plus an upcoming section; links to create and to the calendar. Loading this view also tops up occurrences through the horizon.

### `GET /maintenance/new` · `POST /maintenance`
- **Purpose**: create a one-off maintenance item.
- **Request (POST)**: `title` (required), optional `area_id`, `expected_start_date`, `duration_amount` + `duration_unit`, and optional planning fields (`priority`, `estimated_cost`, `instructions`, `responsible_member_id`, `notes`).
- **Behavior**: creates a `maintenance_work` row with `definition_id` null; status is `unscheduled` when no date, else `planned`. Writes a `created` history entry.

### `GET /maintenance/{id}` · `POST /maintenance/{id}`
- **Purpose**: view/edit a work item (one-off or occurrence), with its history and attachments.
- **Behavior (POST)**: updates editable fields; writes an `edited` history entry.

### `POST /maintenance/{id}/complete`
- **Request**: `completed_at` (required), `actual_cost` (required, ≥ 0 NOK), `responsible_member_id` (required), optional `completed_contractor`.
- **Behavior**: rejects (400) if the cost or responsible member is missing; otherwise sets status `completed`, stores the completion record, writes a `completed` history entry. For an occurrence, generates/keeps the next occurrence at the unchanged anchor.

### `POST /maintenance/{id}/skip`
- **Behavior**: sets status `skipped` (retained, rendered distinctly); writes a `skipped` history entry; does not cancel a definition or its siblings.

### `POST /maintenance/{id}/start`
- **Behavior**: sets an active (planned) item/occurrence to `in_progress`; writes a `started` history entry.

### `POST /maintenance/{id}/postpone`
- **Request**: `new_date` (required, future).
- **Behavior**: updates `expected_start_date`, returns the item to an active status, and writes a `rescheduled` history entry with old/new dates.

### `POST /maintenance/{id}/reopen`
- **Behavior**: returns a completed/skipped item to an active status; writes a `reopened` history entry.

## Recurring definitions

### `GET /maintenance/recurring/new` · `POST /maintenance/recurring`
- **Purpose**: create a recurring definition.
- **Request (POST)**: `title` (required), optional `area_id`, `interval_kind` (`monthly` | `every_n_months` | `annual` | `every_n_years`), `interval_n` (required for `every_n_*`), `anchor_date` (required), optional `duration_*` and defaults.
- **Behavior**: creates the definition and pre-generates occurrences from today through December 31 of next year.

### `GET /maintenance/recurring/{id}` · `POST /maintenance/recurring/{id}`
- **Purpose**: view/edit a definition.
- **Behavior (POST)**: updates the definition; changing the interval regenerates future not-yet-done occurrences from the new cadence while leaving completed/skipped occurrences unchanged.

### `POST /maintenance/recurring/{id}/archive` · `POST /maintenance/recurring/{id}/unarchive`
- **Behavior**: archive stops generation and removes future not-done occurrences (history retained); unarchive resumes and re-materializes through the horizon.

## Views

### `GET /maintenance/upcoming`
- **Purpose**: forward-looking list of dated work ordered by expected start date; may include projected "coming" occurrences beyond the horizon.

### `GET /maintenance/calendar`
- **Query**: optional `year`, `month`.
- **Purpose**: month grid showing dated work on its expected dates, navigable by month.

## Attachments (reused)

- `POST /maintenance_work/{id}/attachments`, `GET /attachments/{id}`, `POST /attachments/{id}/delete` — the shared Slice 0 attachment endpoints, with `maintenance_work` added as an allowed `owner_type` (FR-025).

## Cross-cutting

- **Overdue** is computed for display (start + duration in the past, not completed/skipped); never submitted or stored.
- **CSRF** required on every POST; **auth** required on every route; all responses localized to Nynorsk.
