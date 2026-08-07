# Phase 0 Research: Maintenance Core

Decisions specific to Slice 1. The stack (Python/Starlette/SQLite/Jinja/argon2,
Fly.io) is inherited from Slice 0; these entries cover the maintenance-domain
choices. All honor the constitution (recurrence invariant, history/integrity,
NOK/units, simplicity, Nynorsk, minimal design).

## 1. One-off items and occurrences share one table

- **Decision**: A single `maintenance_work` table represents both one-off maintenance items and generated occurrences; a nullable `definition_id` distinguishes them (null = one-off, set = occurrence).
- **Rationale**: The spec treats "item or occurrence" identically for completion, skip, overdue, postpone, and the views. One table gives a single code path and one set of tests.
- **Alternatives**: Separate `maintenance_item` and `occurrence` tables (duplicates completion/skip/overdue logic and templates); a polymorphic base (needless abstraction for two near-identical shapes).

## 2. Recurrence date math via python-dateutil

- **Decision**: Use `dateutil.relativedelta` to advance a calendar anchor by months/years; `relativedelta` clamps to month length (e.g., Jan 31 + 1 month → Feb 28/29), which matches the month-end edge case.
- **Rationale**: Correct, well-tested calendar arithmetic (leap years, short months) without hand-rolling; keeps `recurrence.py` small and pure.
- **Alternatives**: Manual month/day math (error-prone around month-end and leap years); `dateutil.rrule` (powerful but heavier than the four simple intervals here).

## 3. Materialization horizon: end of the next calendar year

- **Decision**: Occurrences are pre-generated for every anchored date from today through **December 31 of the next calendar year** (calendar-aligned, not a rolling 12 months).
- **Rationale**: Directly implements the clarified requirement — at any time the remainder of the current year plus all of next year are materialized, so a September occurrence 13 months out is still created and the whole upcoming year is planable.
- **Alternatives**: Rolling 12 months (misses late-next-year occurrences); unbounded generation (needless rows); single open occurrence (rejected by the owner).

## 4. Roll-forward without a scheduler

- **Decision**: There is no background job in Slice 0/1. Occurrences are topped up **opportunistically**: on definition create/edit and whenever a maintenance view is loaded, the service calls `ensure_occurrences(active definitions)` to materialize any missing anchored dates through the horizon.
- **Rationale**: Cheap (a handful of rows per definition), deterministic, and keeps the deployment simple. As the year advances, normal use regenerates the tail.
- **Alternatives**: A cron/worker (adds operational complexity not yet warranted); Litestream-side jobs (out of scope). A scheduled job can be added later without changing the data model.

## 5. Overdue is derived, never stored

- **Decision**: Compute overdue in the service/queries from `status`, the expected end date (start + duration), and today; never persist an "overdue" status.
- **Rationale**: Implements FR-016..FR-018; avoids stale flags and nightly recomputation.
- **Alternatives**: Stored/updated overdue flag (needs a job, drifts).

## 6. Money as integer øre; duration as amount + unit

- **Decision**: Store NOK amounts as integer **øre** (`*_ore` columns); store duration as an integer `amount` plus a `unit` of hours/days/weeks, from which a day-granular expected end date is computed.
- **Rationale**: Integer money avoids float rounding; amount+unit matches "a meaningful time delta" and renders cleanly; the app works at date granularity, so hours collapse to the same day.
- **Alternatives**: Float NOK (rounding risk); ISO-8601 duration strings (overkill for this UI).

## 7. Status model

- **Decision**: Statuses are `unscheduled` (no date), `planned` (dated), `in_progress`, `completed`, `skipped`; overdue is derived on top. An item in progress past its expected end is still shown as overdue until completed/skipped.
- **Rationale**: Matches the spec's status list and keeps overdue orthogonal.
- **Alternatives**: Folding overdue into status (rejected — must be derived).

## 8. Frequency change and stopping a definition

- **Decision**: Changing a definition's interval deletes its **future not-yet-done** occurrences and regenerates them from the new cadence through the horizon; completed and skipped occurrences are untouched. Stopping a definition is a **soft-archive** (`archived_at`): generation stops, future not-done occurrences are removed, and completed/skipped history is retained; it can be reactivated.
- **Rationale**: Implements FR-022 and the "removing a definition retains history" edge case using the same soft-archive pattern as Slice 0.
- **Alternatives**: Hard delete (loses history / breaks references); editing past occurrences (violates history integrity).

## 9. History log

- **Decision**: A `maintenance_history` table records events (`created`, `rescheduled`, `completed`, `skipped`, `reopened`, `edited`) per work row, including old/new dates for reschedules.
- **Rationale**: Implements FR-024 (reschedules, completions, skips remain understandable after edits).
- **Alternatives**: Reconstruct history from mutable fields (loses the trail).

## 10. Calendar view

- **Decision**: A server-rendered month grid listing dated work per day, navigable by month; projected "coming" occurrences beyond the horizon are optional.
- **Rationale**: Minimal, dependency-free, matches the design principle.
- **Alternatives**: A JS calendar library (unnecessary weight).

## 11. Attachments reuse

- **Decision**: Reuse the Slice 0 shared attachment capability, adding `maintenance_work` as an allowed `owner_type`.
- **Rationale**: FR-025; no new storage code.

## Remaining NEEDS CLARIFICATION

- None. All Technical Context items are resolved.
