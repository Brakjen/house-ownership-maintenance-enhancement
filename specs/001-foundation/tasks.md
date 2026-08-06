# Tasks: Foundation & Walking Skeleton

**Input**: Design documents in `specs/001-foundation/`
**Feature branch**: `001-foundation`
**Prerequisites**: [plan.md](plan.md), [spec.md](spec.md), [research.md](research.md), [data-model.md](data-model.md), [contracts/http-interface.md](contracts/http-interface.md), [quickstart.md](quickstart.md)

**Tests**: Included. The constitution (Principle X) mandates automated tests for core behavior (auth, recovery, archive integrity, backup/restore), and the plan/quickstart specify pytest + pytest-asyncio. Test tasks are therefore part of each relevant story.

## Format

`- [ ] [ID] [P?] [Story?] Description with file path`

- **[P]**: can run in parallel (different files, no dependency on incomplete tasks)
- **[Story]**: US1–US7; omitted for Setup, Foundational, and Polish tasks
- Paths follow the single server-rendered layout in plan.md (`src/home/`, `tests/`)

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and structure.

- [X] T001 Create the project structure per plan.md (`src/home/{auth,household,property,attachments,migrations,i18n,templates,static/css,static/js}/` and `tests/{unit,integration}/`)
- [X] T002 Initialize the Python 3.12 project with uv and declare dependencies (Starlette, Uvicorn, Jinja2, aiosqlite, argon2-cffi, python-multipart, aioboto3, pytest, pytest-asyncio, httpx) in `pyproject.toml`
- [X] T003 [P] Configure linting/formatting (ruff, black) and pytest (asyncio strict mode) in `pyproject.toml`
- [X] T004 [P] Implement env-driven settings in `src/home/config.py` (DB path, session secret, idle-timeout minutes, object-storage endpoint/region/bucket/keys)

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that every user story depends on.

**⚠️ CRITICAL**: No user story work can begin until this phase is complete.

- [X] T005 Implement `src/home/db.py`: aiosqlite connection helpers and a forward-only migration runner
- [X] T006 Create initial schema migration `src/home/migrations/0001_init.sql` for all entities in data-model.md (account, session, household, household_member, property_profile, property_area, attachment, audit_event)
- [X] T007 [P] Implement the Starlette app factory `src/home/app.py` with middleware: signed session cookies, CSRF protection, static mount, Jinja2 template environment, and error handling
- [X] T008 [P] Create the base layout `src/home/templates/base.html` and the design-token stylesheet `src/home/static/css/tokens.css` (minimal/elegant/modern)
- [X] T009 [P] Create the Nynorsk strings scaffold `src/home/i18n/nn.py` and a template helper for looking up strings
- [X] T010 [P] Implement the audit/observability log helper `src/home/audit.py` writing `audit_event` rows (satisfies FR-030: security/durability event log)
- [X] T011 [P] Create the test harness `tests/conftest.py` with a temporary SQLite database fixture, a fake/local object-storage fixture, and an httpx ASGI client

**Checkpoint**: Foundation ready — user stories can begin.

---

## Phase 3: User Story 1 - Secure access to private property data (Priority: P1) 🎯 MVP

**Goal**: An authenticated app: first-run setup, sign-in/out, recovery-code reset, idle timeout; all data screens gated.
**Independent Test**: Unauthenticated access to any protected route redirects to `/login`; valid sign-in grants access; recovery code resets the password.

### Tests for User Story 1

- [X] T012 [P] [US1] Unit tests for password + recovery-code hashing, session create/refresh/expire, and lockout in `tests/unit/test_auth_service.py`
- [X] T013 [P] [US1] Integration tests for the auth gate, login success/failure/lockout, logout, idle timeout, and recovery reset in `tests/integration/test_auth.py`

### Implementation for User Story 1

- [X] T014 [US1] Implement the auth service in `src/home/auth/service.py` (argon2 password + recovery-code hashing, verification, session lifecycle, failed-login throttling/lockout) — depends on T005, T010
- [X] T015 [US1] Implement the require-auth dependency and idle-timeout enforcement (session `expires_at`) wired into `src/home/app.py`
- [X] T016 [US1] Implement first-run setup routes `GET/POST /setup` in `src/home/auth/routes.py` (create the single account, generate + display the recovery code once) with templates under `src/home/templates/auth/`
- [X] T017 [US1] Implement `GET/POST /login` and `POST /logout` in `src/home/auth/routes.py` with templates
- [X] T018 [US1] Implement `GET/POST /reset` and `POST /recovery-code/regenerate` in `src/home/auth/routes.py` with templates
- [X] T019 [US1] Register and protect auth routes (unauthenticated → `/login`) and emit audit events (login_success/failure, lockout, password_reset, recovery_used)

**Checkpoint**: US1 fully functional and independently testable — MVP reachable.

---

## Phase 4: User Story 2 - Describe the property (Priority: P1)

**Goal**: Create and edit the single property profile with nearly all fields optional; persists across sessions.
**Independent Test**: Save a minimal profile, restart, confirm persistence; add fields and confirm updates persist.

### Tests for User Story 2

- [ ] T020 [P] [US2] Integration test for creating a minimal profile, editing fields, and persistence across restart in `tests/integration/test_property_profile.py`

### Implementation for User Story 2

- [ ] T021 [US2] Implement the profile service (get-or-create singleton, update) in `src/home/property/profile_service.py`
- [ ] T022 [US2] Implement `GET/POST /property` in `src/home/property/profile_routes.py` with the form template `src/home/templates/property/profile.html`
- [ ] T023 [US2] Implement the dashboard `GET /` summarizing the profile and linking to members/areas, with template

**Checkpoint**: US1 + US2 both work independently.

---

## Phase 5: User Story 3 - Maintain household members (Priority: P1)

**Goal**: Add, edit, and archive household members as records; archived members are retained.
**Independent Test**: Add a member, edit, archive; the archived member is retained and marked archived.

### Tests for User Story 3

- [ ] T024 [P] [US3] Integration test for add/edit/archive/unarchive and archived-retention in `tests/integration/test_members.py`

### Implementation for User Story 3

- [ ] T025 [US3] Implement the members service (create/edit/archive/unarchive, list active + archived) in `src/home/household/service.py`
- [ ] T026 [US3] Implement member routes (list/new/create/edit/update/archive/unarchive) in `src/home/household/routes.py` with templates under `src/home/templates/household/`

**Checkpoint**: US1–US3 work independently.

---

## Phase 6: User Story 4 - Organize the property into areas (Priority: P1)

**Goal**: Seeded default areas plus rename/add/archive; archived areas retained.
**Independent Test**: Seeded defaults appear after setup; rename/add/archive persist and archived areas are retained.

### Tests for User Story 4

- [ ] T027 [P] [US4] Integration test for seeded defaults, rename/add, and archive/retention in `tests/integration/test_areas.py`

### Implementation for User Story 4

- [ ] T028 [US4] Implement the areas service (seed defaults, create/rename/reorder/archive/unarchive, list) in `src/home/property/areas_service.py`
- [ ] T029 [US4] Hook default-area seeding into first-run setup (invoked from `POST /setup` in `src/home/auth/routes.py`) — depends on T016, T028
- [ ] T030 [US4] Implement area routes (list/create/update/archive/unarchive) in `src/home/property/areas_routes.py` with templates

**Checkpoint**: US1–US4 work independently.

---

## Phase 7: User Story 5 - Automatic backup and recovery (Priority: P1)

**Goal**: Automatic daily-or-better SQLite backups to EU object storage with 30-day retention, restorable; attachments durable in object storage.
**Independent Test**: A backup exists without user action; deleting and restoring the database recovers all data with ≤24h loss.

### Tests for User Story 5

- [ ] T031 [P] [US5] Backup/restore drill test (replicate the SQLite DB, delete it, restore, verify all rows **and a previously uploaded attachment** are recoverable) in `tests/integration/test_backup_restore.py`

### Implementation for User Story 5

- [ ] T032 [US5] Add `litestream.yml` at the repository root: continuous replication of the SQLite DB to the EU object-storage bucket with 30-day retention; **also enable versioning + a 30-day non-current-version lifecycle on the attachments bucket** so uploaded files are recoverable (FR-019)
- [ ] T033 [US5] Implement the restore runbook + a scripted restore command **(including attachment recovery)**, and emit `backup_completed` / `restore_performed` audit events; document the procedure in `specs/001-foundation/quickstart.md`
- [ ] T034 [US5] Provide the container entrypoint that runs the Litestream sidecar alongside the app (referenced by the Dockerfile in Polish)

**Checkpoint**: US1–US5 (all P1) form the first shippable increment.

---

## Phase 8: User Story 6 - Attach files and photos (Priority: P2)

**Goal**: Shared attachment capability (images + PDF ≤25 MB) on records; attachments included in backups.
**Independent Test**: Attach a JPEG and a PDF (retrievable); a 30 MB file and a `.exe` are rejected; attachments survive a restore.

### Tests for User Story 6

- [ ] T035 [P] [US6] Unit test for attachment validation (allowed types jpeg/png/heic/webp/pdf; reject >25 MB and unsupported types) in `tests/unit/test_attachments.py`
- [ ] T036 [P] [US6] Integration test for upload/retrieve, rejection, and survival across restore in `tests/integration/test_attachments.py`

### Implementation for User Story 6

- [ ] T037 [US6] Implement the attachment service (validate type/size, stream put/get to object storage, record `attachment` rows) in `src/home/attachments/service.py`
- [ ] T038 [US6] Implement attachment routes (`POST /{owner_type}/{owner_id}/attachments`, `GET /attachments/{id}`, `POST /attachments/{id}/delete`) in `src/home/attachments/routes.py`
- [ ] T039 [US6] Integrate the attachment UI into the profile, member, and area pages (template partials) — depends on T022, T026, T030

**Checkpoint**: US1–US6 work independently.

---

## Phase 9: User Story 7 - Norwegian (Nynorsk) interface (Priority: P2)

**Goal**: All primary screens presented in Nynorsk.
**Independent Test**: Navigate the main screens; labels, buttons, and messages are Nynorsk.

### Tests for User Story 7

- [ ] T040 [P] [US7] Integration test asserting key labels/messages on primary screens are Nynorsk in `tests/integration/test_localization.py`

### Implementation for User Story 7

- [ ] T041 [US7] Complete the Nynorsk strings for every screen in `src/home/i18n/nn.py`
- [ ] T042 [US7] Ensure all templates and error messages use the i18n strings (remove any hardcoded text) across `src/home/templates/`

**Checkpoint**: All user stories independently functional.

---

## Phase 10: Polish & Cross-Cutting Concerns

- [ ] T043 [P] Add deployment `Dockerfile` and `fly.toml` (app + Litestream sidecar + volume for the live SQLite file)
- [ ] T044 [P] Security hardening pass: secure/HttpOnly/SameSite cookie flags, security headers, CSRF coverage on all forms, lockout tuning
- [ ] T045 [P] Design polish: apply design tokens consistently across all screens (minimal/elegant/modern)
- [ ] T046 [P] Additional edge-case unit tests (session expiry mid-request, lockout cooldown, restore-overwrite confirmation) in `tests/unit/`
- [ ] T047 Run the full `specs/001-foundation/quickstart.md` validation (all 10 scenarios)
- [ ] T048 Update `README.md` with run, test, and deploy instructions

---

## Dependencies & Execution Order

### Phase dependencies

- **Setup (Phase 1)** → no dependencies.
- **Foundational (Phase 2)** → depends on Setup; **blocks all user stories**.
- **User Stories (Phases 3–9)** → depend on Foundational. US1 is the auth gate that US2–US7 sit behind; each story remains independently testable once US1 exists.
- **Polish (Phase 10)** → depends on the targeted stories being complete.

### Cross-story dependencies

- **US2–US7** depend on **US1** (authenticated access) and Foundational.
- **US4** seeding (T029) depends on the US1 setup route (T016).
- **US6** UI integration (T039) depends on the profile/member/area pages (T022, T026, T030); the attachment service/routes are otherwise independent.
- **US5** DB backup is independent; full "attachments survive restore" coverage benefits from US6 storing files in object storage.

### Within each story

- Tests are written first and expected to fail before implementation.
- Services before routes; routes before UI integration.

### Parallel opportunities

- Setup: T003, T004 in parallel.
- Foundational: T007–T011 in parallel after T005/T006.
- Each story's `[P]` test tasks run together; different-file tasks within a story run in parallel.
- With capacity, US2, US3, US4 (all P1, mostly separate files) can proceed in parallel once US1 lands.

## Parallel example: Foundational

```bash
# After T005 (db) and T006 (migration), launch in parallel:
Task: "App factory + middleware in src/home/app.py"          # T007
Task: "Base template + tokens.css"                            # T008
Task: "Nynorsk strings scaffold in src/home/i18n/nn.py"       # T009
Task: "Audit log helper in src/home/audit.py"                 # T010
Task: "Test harness in tests/conftest.py"                     # T011
```

## Implementation Strategy

### MVP first

1. Phase 1 (Setup) → Phase 2 (Foundational) → Phase 3 (US1).
2. **Stop and validate** US1 independently (auth gate, setup + recovery, idle timeout).
3. US1 is the minimum shippable slice.

### Incremental delivery (recommended first release = all P1)

Add US2 → US3 → US4 → US5, validating each independently. Completing **US1–US5** delivers the full secure, described, organized, backed-up foundation. Then add the P2 stories US6 (attachments) and US7 (Nynorsk polish).

## Notes

- `[P]` = different files, no dependency on incomplete tasks.
- `[Story]` labels map tasks to stories for traceability; Setup/Foundational/Polish carry no story label.
- Commit after each task or logical group; stop at any checkpoint to validate a story independently.
- Total tasks: 48.
