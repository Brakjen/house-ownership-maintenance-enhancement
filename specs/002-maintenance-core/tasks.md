# Tasks: Maintenance Core

**Input**: Design documents in `specs/002-maintenance-core/`
**Feature branch**: `feat/slice-1`
**Prerequisites**: [plan.md](plan.md), [spec.md](spec.md), [research.md](research.md), [data-model.md](data-model.md), [contracts/http-interface.md](contracts/http-interface.md), [quickstart.md](quickstart.md)

**Tests**: Included. The constitution (Principle X) requires automated tests for core behavior (recurrence math, anchor invariant, completion rules, overdue derivation, frequency change), and the quickstart specifies pytest.

**Builds on Slice 0** (merged): auth, property areas, household members, shared attachments, backup. Extends the existing `src/home/` app.

## Format

`- [ ] [ID] [P?] [Story?] Description with file path`

- **[P]**: can run in parallel (different files, no dependency on incomplete tasks)
- **[Story]**: US1–US9; omitted for Setup, Foundational, and Polish tasks

---

## Phase 1: Setup

- [X] T001 Add `python-dateutil` to `pyproject.toml` dependencies and run `uv sync`
- [X] T002 [P] Create the `src/home/maintenance/` package (`__init__.py`) and register a placeholder `GET /maintenance` route plus a dashboard link in `src/home/app.py` and `src/home/templates/index.html`

---

## Phase 2: Foundational (Blocking Prerequisites)

**⚠️ CRITICAL**: No user story work can begin until this phase is complete.

- [X] T003 Create migration `src/home/migrations/0002_maintenance.sql` for `maintenance_definition`, `maintenance_work`, and `maintenance_history` per data-model.md
- [X] T004 Implement the pure recurrence module `src/home/maintenance/recurrence.py` (interval math with `dateutil.relativedelta`, month-end clamping, end-of-next-calendar-year horizon, and generation of anchored dates within a window)
- [X] T005 [P] Unit tests for recurrence in `tests/unit/test_recurrence.py` (monthly, every-N-months, annual, every-N-years; Jan-31 → Feb clamp; leap year; calendar-year horizon)
- [X] T006 Implement `src/home/maintenance/service.py` base: work and definition row helpers, status and overdue derivation, history logging, and `ensure_occurrences()` generation/top-up
- [X] T007 [P] Add `maintenance_work` to the allowed `owner_type` values in `src/home/attachments/routes.py`
- [X] T008 [P] Add maintenance Nynorsk strings to `src/home/i18n/nn.py`

**Checkpoint**: Foundation ready — user stories can begin.

---

## Phase 3: User Story 1 - Record one-off maintenance (Priority: P1) 🎯 MVP

**Goal**: Create, view, and edit one-off maintenance items (unscheduled or dated).
**Independent Test**: Create an item with only a title and area (unscheduled); add a date + duration and confirm persistence.

- [X] T009 [P] [US1] Integration test for one-off create/edit, unscheduled vs planned, and marking an item as started (in progress) in `tests/integration/test_maintenance_oneoff.py`
- [X] T010 [US1] Implement one-off create/update/get and a `start_work` transition (planned → in_progress, with `started` history) in `src/home/maintenance/service.py`
- [X] T011 [US1] Implement `GET /maintenance`, `GET/POST /maintenance/new`, `GET/POST /maintenance/{id}`, and `POST /maintenance/{id}/start` (mark in progress) in `src/home/maintenance/routes.py` with `templates/maintenance/list.html` and `item_form.html`

**Checkpoint**: US1 works independently — MVP reachable.

---

## Phase 4: User Story 2 - Define recurring maintenance (Priority: P1)

**Goal**: Create recurring definitions whose occurrences are pre-generated through the end of next calendar year, with anchors that never drift.
**Independent Test**: Create an annual definition; confirm an occurrence exists at the anchor; complete it late and confirm the next stays anchored; a quarterly definition shows all occurrences through the horizon.

- [X] T012 [P] [US2] Integration test for occurrence generation, the calendar-year horizon, the anchor invariant, and skip-keeps-siblings in `tests/integration/test_maintenance_recurring.py`
- [X] T013 [US2] Implement definition create/update/archive and occurrence generation (via recurrence + `ensure_occurrences`, copying defaults) in `src/home/maintenance/service.py`
- [X] T014 [US2] Implement `GET/POST /maintenance/recurring/new`, `GET/POST /maintenance/recurring/{id}`, and archive/unarchive in `src/home/maintenance/routes.py` with `templates/maintenance/definition_form.html`

**Checkpoint**: US1 + US2 both work independently.

---

## Phase 5: User Story 3 - Complete work (Priority: P1)

**Goal**: Complete an item/occurrence with completion date, actual cost in NOK, responsible member, and optional contractor.
**Independent Test**: Complete with cost + responsible member (zero cost allowed); confirm rejection when either is missing; completed record remains editable.

- [X] T015 [P] [US3] Integration test for completion rules (cost + responsible required, zero allowed, editable, next occurrence generated) in `tests/integration/test_maintenance_complete_skip.py`
- [X] T016 [US3] Implement `complete_work` in `src/home/maintenance/service.py` (validate cost + responsible member; write completion + `completed` history; regenerate the next occurrence for definitions)
- [X] T017 [US3] Implement `POST /maintenance/{id}/complete` in `src/home/maintenance/routes.py` with `templates/maintenance/complete.html`

**Checkpoint**: US1–US3 work independently.

---

## Phase 6: User Story 4 - Skip work (Priority: P1)

**Goal**: Skip an item/occurrence, retained in history and distinct from completed.
**Independent Test**: Skip an occurrence; confirm it is retained, marked skipped, and does not cancel future occurrences.

- [X] T018 [P] [US4] Integration test for skip retention and distinct rendering in `tests/integration/test_maintenance_complete_skip.py`
- [X] T019 [US4] Implement `skip_work` (status `skipped` + `skipped` history) in `src/home/maintenance/service.py`
- [X] T020 [US4] Implement `POST /maintenance/{id}/skip` and render skipped work distinctly in the list

**Checkpoint**: US1–US4 work independently.

---

## Phase 7: User Story 5 - See overdue work (Priority: P1)

**Goal**: Derive and surface overdue maintenance (start + duration passed, not completed/skipped).
**Independent Test**: An item with start + duration in the past shows overdue; completing/skipping/postponing clears it.

- [X] T021 [P] [US5] Integration test for overdue derivation in `tests/integration/test_maintenance_overdue.py`
- [X] T022 [US5] Implement overdue derivation used by the list and upcoming views in `src/home/maintenance/service.py`
- [X] T023 [US5] Highlight overdue work in `templates/maintenance/list.html`

**Checkpoint**: US1–US5 (all P1) form the first shippable increment.

---

## Phase 8: User Story 6 - Postpone work (Priority: P2)

**Goal**: Push an item's date later, recording the reschedule.
**Independent Test**: Postpone to a future date; the date changes, a reschedule is logged, and it is no longer overdue.

- [X] T024 [P] [US6] Integration test for postpone (date change, history, overdue cleared) in `tests/integration/test_maintenance_overdue.py`
- [X] T025 [US6] Implement `postpone_work` (new date, `rescheduled` history, active status) in `src/home/maintenance/service.py`
- [X] T026 [US6] Implement `POST /maintenance/{id}/postpone` and the postpone UI action

**Checkpoint**: US1–US6 work independently.

---

## Phase 9: User Story 7 - Upcoming list and calendar (Priority: P2)

**Goal**: Forward-looking list and month calendar of maintenance.
**Independent Test**: The upcoming list is ordered by date; the calendar shows items on their expected dates.

- [X] T027 [P] [US7] Integration test for upcoming ordering and calendar placement in `tests/integration/test_maintenance_views.py`
- [X] T028 [US7] Implement `GET /maintenance/upcoming` in `src/home/maintenance/routes.py` with `templates/maintenance/upcoming.html`
- [X] T029 [US7] Implement `GET /maintenance/calendar` (month grid, `?year`/`?month`) with `templates/maintenance/calendar.html`

**Checkpoint**: US1–US7 work independently.

---

## Phase 10: User Story 8 - Change a recurring frequency (Priority: P2)

**Goal**: Change a definition's interval; future not-done occurrences re-cadence while history is untouched.
**Independent Test**: Change interval; confirm future occurrences update and completed/skipped remain unchanged.

- [X] T030 [P] [US8] Integration test for frequency change in `tests/integration/test_maintenance_recurring.py`
- [X] T031 [US8] Implement interval-change handling in `src/home/maintenance/service.py` (delete future not-done occurrences, regenerate from the new cadence)

**Checkpoint**: US1–US8 work independently.

---

## Phase 11: User Story 9 - Optional planning details (Priority: P3)

**Goal**: Enrich items/occurrences with optional details and attachments.
**Independent Test**: Add priority, estimated cost, instructions, assigned member, notes, and an attachment; all persist and stay optional.

- [X] T032 [P] [US9] Integration test for optional fields and an attachment on an item in `tests/integration/test_maintenance_details.py`
- [X] T033 [US9] Add optional planning fields (priority, estimated cost, instructions, responsible member, notes, related equipment) to the item and definition forms and service handling
- [X] T034 [US9] Integrate the shared attachment UI on maintenance item pages (`owner_type` `maintenance_work`)

**Checkpoint**: All user stories independently functional.

---

## Phase 12: Polish & Cross-Cutting Concerns

- [X] T035 [P] Show the item's history (`maintenance_history`) on the detail page
- [X] T036 [P] Implement `POST /maintenance/{id}/reopen` for completed/skipped items, with a `reopened` history entry
- [X] T037 [P] Design polish: apply design tokens to the list and calendar, and style overdue/skipped states
- [X] T038 Run the full `specs/002-maintenance-core/quickstart.md` validation (all 10 scenarios)
- [X] T039 Ensure `ruff` is clean and the full `pytest` suite is green; add a brief maintenance note to `README.md`

---

## Dependencies & Execution Order

### Phase dependencies

- **Setup (Phase 1)** → no dependencies.
- **Foundational (Phase 2)** → depends on Setup; **blocks all user stories**. `recurrence.py` (T004) and the service base (T006) underpin generation and overdue.
- **User Stories (Phases 3–11)** → depend on Foundational. US1 establishes the work model that US3–US6, US9 build on; US2 establishes definitions/occurrences that US8 and the views (US7) build on.
- **Polish (Phase 12)** → after the targeted stories.

### Cross-story dependencies

- **US3, US4, US5, US6, US9** depend on **US1** (the work model + routes).
- **US7** and **US8** depend on **US2** (definitions/occurrences).
- **US5 overdue** and **US7 views** consume both one-off items (US1) and occurrences (US2).
- Attachments owner type (T007) is foundational; US9 (T034) adds the UI.

### Parallel opportunities

- Foundational: T005, T007, T008 in parallel (after T003/T004/T006 where needed).
- Each story's `[P]` test task runs alongside others; with capacity, US3/US4/US5 can proceed in parallel once US1 lands.

## Implementation Strategy

### MVP first

Setup → Foundational → **US1** (one-off items). Stop and validate: create/edit an item. Then **US2** (recurring) to reach the core value.

### Incremental delivery (first release = all P1)

Add US2 → US3 → US4 → US5, validating each. Completing **US1–US5** delivers dependable one-off and recurring maintenance with completion, skip, and overdue. Then the P2 stories (US6 postpone, US7 views, US8 frequency change) and P3 (US9).

## Notes

- `[P]` = different files, no dependency on incomplete tasks.
- Keep `recurrence.py` pure (no DB) so the anchor invariant and clamping are unit-tested directly.
- Commit after each task or logical group; stop at any checkpoint to validate a story.
- Total tasks: 39.
