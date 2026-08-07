# Quickstart & Validation: Maintenance Core

Extends the running Slice 0 app with the maintenance domain. Setup and run are
unchanged (see the repository [README](../../README.md)); this guide validates
Slice 1 end-to-end. Implementation details live in [data-model.md](data-model.md)
and [contracts/http-interface.md](contracts/http-interface.md).

## Prerequisites

- A working Slice 0 app (`uv sync --extra dev`), signed in (open `/setup` on a fresh DB)
- New dependency `python-dateutil` installed via `uv sync`
- Migration `0002_maintenance.sql` applied automatically at startup

## Run & test

```bash
uv run uvicorn home.app:app --reload     # http://127.0.0.1:8000/maintenance
uv run pytest                            # includes the new maintenance tests
uv run ruff check src tests
```

## Manual validation scenarios

Each maps to a user story (US) and success criteria (SC).

1. **One-off item (US1)**: at `/maintenance/new`, create an item with only a title and area → it appears as unscheduled; add a start date + duration → it becomes planned and persists.
2. **Recurring definition + one-year materialization (US2 / SC-008)**: create a definition recurring every 3 months anchored to a date → occurrences are pre-generated through December 31 of next year (a quarterly task shows four per year; a twice-a-year pair of annual definitions shows both). ✅ when all occurrences through the horizon exist.
3. **Anchor invariant (US2 / SC-001)**: complete an August-1 annual occurrence on August 20 → the next occurrence is still anchored to August 1 next year. Skip an occurrence → future occurrences remain. ✅ when the anchor never drifts.
4. **Complete work (US3 / SC-002)**: complete an item with a completion date, an actual cost in NOK, and a responsible household member (optionally a contractor) → recorded and editable. Try to complete without a cost or without a responsible member → rejected. A zero cost is accepted. ✅ when completion enforces cost + responsible member.
5. **Skip work (US4 / SC-004)**: skip an occurrence → it stays in history, marked distinctly from completed, and does not cancel future occurrences.
6. **Overdue (US5 / SC-003)**: create an item whose start + duration is in the past and is not completed/skipped → flagged overdue; complete, skip, or postpone it to the future → no longer overdue.
7. **Postpone (US6)**: postpone an item to a later date → the date changes, a reschedule is recorded in history, and it is no longer overdue.
8. **Upcoming + calendar (US7 / SC-007)**: open `/maintenance/upcoming` (ordered by date) and `/maintenance/calendar` (items on their expected dates).
9. **Change frequency (US8 / SC-005)**: change a definition's interval → future not-yet-done occurrences re-cadence while completed/skipped history is unchanged.
10. **Optional details + attachments (US9)**: add priority, estimated cost, instructions, an assigned member, notes, and an attachment to an item → all persist and remain optional.

## Automated coverage

- **Unit** (`tests/unit/test_recurrence.py`): anchor math, month-end clamping (Jan 31 → Feb 28/29), leap years, and the end-of-next-calendar-year horizon.
- **Integration**: one-off CRUD; recurring generation + anchor invariant + frequency change; completion rules (cost/responsible required, zero allowed); skip retention; overdue derivation and postpone.

## Done when

All ten scenarios pass and the automated suite is green.
