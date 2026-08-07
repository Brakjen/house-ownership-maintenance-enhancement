# Implementation Plan: Maintenance Core

**Branch**: `feat/slice-1` | **Date**: 2026-08-07 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/002-maintenance-core/spec.md`

**Note**: This template is filled in by the `/speckit.plan` command; its definition describes the execution workflow.

## Summary

Extend the existing HOME app (Slice 0) with the maintenance domain: one-off maintenance items and calendar-anchored recurring definitions whose occurrences are pre-generated through the end of the next calendar year. Work can be completed (recording completion date, actual cost in NOK, a responsible household member, and an optional contractor), skipped (retained in history), postponed, and is derived as overdue when its start date plus duration has passed. The homeowner sees upcoming and calendar views. Technical approach: a new `maintenance` package on the same Python/Starlette/SQLite stack, a unified `maintenance_work` table for both one-off items and occurrences (nullable definition link), a `maintenance_definition` table, a pure recurrence module using `dateutil.relativedelta` for anchor-safe date math, a history log, Jinja/Nynorsk templates, and reuse of the Slice 0 shared attachment capability.

## Technical Context

**Language/Version**: Python 3.12 (existing app)

**Primary Dependencies**: Starlette, Uvicorn, Jinja2, aiosqlite, argon2-cffi (existing); add `python-dateutil` for anchor-safe month/year date math (month-end clamping)

**Storage**: SQLite via aiosqlite; new forward migration `0002_maintenance.sql` adds maintenance tables; NOK amounts stored as integer øre

**Testing**: pytest + pytest-asyncio (strict), httpx ASGI client (existing harness)

**Target Platform**: Linux server on Fly.io; desktop-first browsers, Nynorsk UI

**Project Type**: Web application (server-rendered, single deployable) — extends the existing `src/home/` app

**Performance Goals**: single-user; generating one calendar year of occurrences is a handful of rows per definition; typical page render < 200 ms

**Constraints**: calendar-anchored recurrence invariant (anchors never drift); occurrences materialized through the end of the next calendar year; overdue derived (not stored); NOK currency, Low/Medium/High priority, duration as a meaningful delta; minimal/elegant/modern UI

**Scale/Scope**: dozens of items and definitions; a few screens (list, item form, definition form, complete, upcoming, calendar)

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Assessment |
|---|---|
| I. Proportionate Security & Privacy | PASS — all maintenance routes sit behind the existing auth gate + CSRF; no new surface. |
| II. Data Durability | PASS — new tables live in the same SQLite DB (Litestream) and attachments in object storage; covered by existing backup. |
| III. Localization | PASS — all new screens/strings in Nynorsk via `i18n/nn.py`; code in English. |
| IV. AI-Readiness | PASS — structured relational maintenance data (definitions, occurrences, completion, history) is clean future AI context. |
| V. History & Integrity | PASS — completed/skipped work retained and editable; a history log records reschedules/completions/skips; definitions soft-archived, occurrences never silently lost. |
| VI. Calendar-Anchored Recurrence Invariant | PASS — occurrences anchor to the definition; completing early/late or skipping never shifts future anchors (central to this slice). |
| VII. Simple by Default | PASS — a one-off item needs only a title + area; everything else optional. |
| VIII. Money & Units | PASS — NOK (stored as integer øre), Low/Medium/High priority, duration as amount + unit. |
| IX. Product Boundaries | PASS — one household/property; maintenance-kind only; web app desktop-first. |
| X. Engineering Discipline | PASS — automated tests for recurrence math, anchor invariant, completion rules, overdue derivation, and frequency change; scope limited to Slice 1. |
| XI. Minimal, Elegant, Modern Design | PASS — reuses the design-token system; calendar/list kept clean. |

**Result**: PASS — no violations; Complexity Tracking not required. Re-checked after Phase 1 design: still PASS (unified work table and a pure recurrence module keep the design simple; no new projects or patterns beyond need).

## Project Structure

### Documentation (this feature)

```text
specs/[###-feature]/
├── plan.md              # This file (/speckit.plan command output)
├── research.md          # Phase 0 output (/speckit.plan command)
├── data-model.md        # Phase 1 output (/speckit.plan command)
├── quickstart.md        # Phase 1 output (/speckit.plan command)
├── contracts/           # Phase 1 output (/speckit.plan command)
└── tasks.md             # Phase 2 output (/speckit.tasks command - NOT created by /speckit.plan)
```

### Source Code (repository root)

```text
src/home/
├── maintenance/               # NEW package
│   ├── recurrence.py          # pure anchor/interval date math + materialization window
│   ├── service.py             # items, definitions, occurrence generation, complete/skip/postpone, overdue, history
│   └── routes.py              # HTTP routes for list, item/definition forms, complete, calendar, upcoming
├── migrations/
│   └── 0002_maintenance.sql   # NEW: maintenance_definition, maintenance_work, maintenance_history
├── templates/maintenance/     # NEW: list, item_form, definition_form, complete, calendar, upcoming
├── i18n/nn.py                 # extended with maintenance strings
├── attachments/routes.py      # extended: allow owner_type "maintenance_work"
└── app.py                     # extended: register maintenance routes + dashboard link

tests/
├── unit/
│   └── test_recurrence.py     # anchor math, month-end clamping, calendar-year horizon
└── integration/
    ├── test_maintenance_oneoff.py
    ├── test_maintenance_recurring.py   # generation, anchor invariant, frequency change
    ├── test_maintenance_complete_skip.py
    └── test_maintenance_overdue.py
```

**Structure Decision**: Extend the existing single server-rendered app with a `maintenance` package that mirrors the Slice 0 layout (service + routes + templates). A pure `recurrence.py` isolates date math so it is unit-testable without the database. One-off items and recurring occurrences share one `maintenance_work` table (nullable `definition_id`) so completion, skip, overdue, and views have a single code path.

## Complexity Tracking

No constitution violations; no entries required.
