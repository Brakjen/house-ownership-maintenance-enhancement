# Phase 1 Data Model: Maintenance Core

New entities for Slice 1. Timestamps are UTC ISO-8601; dates are ISO `YYYY-MM-DD`.
NOK amounts are integer **øre**. "Soft-archive" means setting `archived_at`.
Builds on Slice 0 tables (`property_area`, `household_member`, `attachment`).

> **Superseded by migration `0003_work_item.sql` (Option C1).** After Slice 1
> shipped, `maintenance_work` was renamed to **`work_item`** with a new
> **`kind`** column (`'maintenance'` here), and `maintenance_history` to
> **`work_history`**; the attachment `owner_type` `maintenance_work` became
> `work_item`. `maintenance_definition` is unchanged (a maintenance-only
> recurrence satellite). Read the names below as their renamed equivalents;
> enhancement (Slice 2) reuses the same `work_item` core via `kind =
> 'enhancement'`.

## Entities

### maintenance_definition (recurring template)

| Field | Type | Notes |
|-------|------|-------|
| id | integer PK | |
| title | text, not null | Non-empty. |
| area_id | integer, nullable FK → property_area(id) | Property area. |
| interval_kind | text, not null | `monthly`, `every_n_months`, `annual`, `every_n_years`. |
| interval_n | integer, nullable | Required for the `every_n_*` kinds (≥ 1). |
| anchor_date | text (date), not null | Reference date defining the recurring day/month. |
| duration_amount | integer, nullable | With `duration_unit`. |
| duration_unit | text, nullable | `hours`, `days`, or `weeks`. |
| priority | text, nullable | `low`, `medium`, `high`. |
| estimated_cost_ore | integer, nullable | Default estimated cost (NOK øre). |
| instructions | text, nullable | |
| responsible_member_id | integer, nullable FK → household_member(id) | Default organizer. |
| related_equipment | text, nullable | Free-text reference (equipment inventory is Slice 4). |
| notes | text, nullable | |
| archived_at | text, nullable | Soft-archive stops generation. |
| created_at / updated_at | text | |

**Rules**: title non-empty; `interval_n` required and ≥ 1 for `every_n_*`; archiving stops generation and removes future not-done occurrences while retaining history; defaults are copied onto occurrences at generation.

### maintenance_work (one-off item OR occurrence)

| Field | Type | Notes |
|-------|------|-------|
| id | integer PK | |
| definition_id | integer, nullable FK → maintenance_definition(id) | Null = one-off item; set = occurrence. |
| title | text, not null | For occurrences, copied from the definition. |
| area_id | integer, nullable FK → property_area(id) | |
| status | text, not null | `unscheduled`, `planned`, `in_progress`, `completed`, `skipped`. |
| expected_start_date | text (date), nullable | Null → status `unscheduled`. |
| duration_amount | integer, nullable | With `duration_unit`. |
| duration_unit | text, nullable | `hours`/`days`/`weeks`. |
| priority | text, nullable | `low`/`medium`/`high`. |
| estimated_cost_ore | integer, nullable | NOK øre. |
| instructions | text, nullable | |
| responsible_member_id | integer, nullable FK → household_member(id) | Organizer / assignee. |
| notes | text, nullable | |
| completed_at | text (date), nullable | Set on completion. |
| actual_cost_ore | integer, nullable | Required on completion (0 allowed). |
| completed_contractor | text, nullable | Optional external contractor/business. |
| created_at / updated_at | text | |

**Rules**:
- One-off create needs only `title` (+ area); scheduling and planning fields optional.
- `expected_start_date` null ⇒ `unscheduled`; set ⇒ `planned` (until in progress/completed/skipped).
- **Completion** requires `completed_at`, `actual_cost_ore` (≥ 0), and a `responsible_member_id`; `completed_contractor` optional. Completed records remain editable.
- **Skip** sets status `skipped`; the row is retained and rendered distinctly.
- **Occurrences** are generated with their own dates/defaults and are edited/completed/skipped independently; completing or skipping one never changes sibling anchors.

### maintenance_history

| Field | Type | Notes |
|-------|------|-------|
| id | integer PK | |
| work_id | integer, not null FK → maintenance_work(id) | |
| event_type | text, not null | `created`, `started`, `rescheduled`, `completed`, `skipped`, `reopened`, `edited`. |
| occurred_at | text | UTC timestamp. |
| old_date | text (date), nullable | For reschedules. |
| new_date | text (date), nullable | For reschedules. |
| detail | text, nullable | Non-sensitive context. |

**Rules**: append-only; postpone writes a `rescheduled` entry with old/new dates; completion and skip write their events. History stays understandable after later edits.

### attachment (reused from Slice 0)

Add `maintenance_work` to the allowed `owner_type` values so files can be attached to items and occurrences (FR-025). No schema change.

## Derived values (not stored)

- **Expected end date** = `expected_start_date` + duration (day granularity; hours collapse to the same day). Null duration ⇒ end = start.
- **Overdue** = status ∈ {planned, in_progress} AND expected end date < today. (Unscheduled items have no date and are never overdue.)
- **Materialization horizon** = December 31 of next calendar year.

## Relationships

- `maintenance_definition` 1—N `maintenance_work` (occurrences) via `definition_id`.
- `maintenance_work` N—1 `property_area` and N—1 `household_member` (responsible).
- `maintenance_work` 1—N `maintenance_history`.
- `maintenance_work` 1—N `attachment` (owner_type `maintenance_work`).

## State transitions (maintenance_work)

- `unscheduled` → `planned` (a start date is set) → `in_progress` (homeowner marks it started) → `completed` | `skipped`.
- `planned`/`in_progress`/overdue → `planned` via **postpone** (new future date; logged).
- `completed`/`skipped` remain editable; may be `reopened` to an active status (logged).
- **Overdue** is derived on top of `planned`/`in_progress`, never a stored status.

## Occurrence generation (maintenance_definition)

- On create/edit and on maintenance-view loads, materialize every anchored date from today through the horizon that has no occurrence yet.
- Changing `interval_kind`/`interval_n` deletes future not-done occurrences and regenerates from the new cadence; completed/skipped occurrences are untouched.
- Archiving the definition stops generation and removes future not-done occurrences; history is retained.

## Migration

Forward migration `src/home/migrations/0002_maintenance.sql` creates
`maintenance_definition`, `maintenance_work`, and `maintenance_history`; applied
by the existing migration runner at startup.
