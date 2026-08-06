# Implementation Plan: Foundation & Walking Skeleton

**Branch**: `001-foundation` | **Date**: 2026-08-06 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/001-foundation/spec.md`

**Note**: This template is filled in by the `/speckit.plan` command; its definition describes the execution workflow.

## Summary

Deliver the secure, backed-up foundation of HOME: an authenticated single-household web app where the homeowner describes their property, organizes it into customizable areas, maintains household members as records, and attaches files/photos — all persisted durably with automatic daily backups that are restorable for 30 days. Technical approach: a server-rendered Python/Starlette web app using SQLite (via aiosqlite) for structured data with Litestream continuous replication to EU object storage for backups, S3-compatible object storage for attachments, Jinja2 templates in Nynorsk with a small design-token CSS system, session-cookie auth (argon2 hashing, recovery-code reset, ~30–60 min idle timeout), deployed on Fly.io and tested with pytest/pytest-asyncio.

## Technical Context

**Language/Version**: Python 3.12

**Primary Dependencies**: Starlette, Uvicorn, Jinja2, aiosqlite, argon2-cffi (password + recovery-code hashing), python-multipart (uploads), an S3-compatible client (aioboto3/boto3); Litestream as an ops sidecar for SQLite backup/restore

**Storage**: SQLite (structured data) via aiosqlite; S3-compatible object storage (EU region) for attachments; Litestream replicates the SQLite database to the same object storage

**Testing**: pytest + pytest-asyncio (strict mode), httpx ASGI test client

**Target Platform**: Linux server on Fly.io; modern desktop browsers first, phone-friendly layout deferred

**Project Type**: Web application (server-rendered, single deployable)

**Performance Goals**: single-user workload; typical page render < 200 ms server-side; uploads up to 25 MB handled without blocking the event loop

**Constraints**: low running cost (storage target well under a few USD/month); automatic daily backups that are restorable with 30-day retention and ≤24h RPO; Nynorsk UI with English code; proportionate security (no enterprise complexity); minimal, elegant, modern UI

**Scale/Scope**: 1 household, 1 property, a small number of members; modest data volume (tens of GB of attachments over years); Slice 0 is roughly 6 screens (first-run setup, sign-in/reset, property profile, members, areas, attachment handling)

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Assessment |
|---|---|
| I. Proportionate Security & Privacy | PASS — all routes auth-gated; argon2 password + recovery-code hashing; signed session cookies with ~30–60 min idle expiry; failed-login throttling/lockout; TLS via Fly.io; CSRF protection on forms. No enterprise-grade complexity. |
| II. Data Durability | PASS — Litestream continuous replication plus daily restore points to EU object storage (30-day retention); attachments in durable object storage; documented restore drill. Off-device and low-cost. |
| III. Localization | PASS — Jinja templates and user-facing strings in Nynorsk; code, identifiers, and comments in English. |
| IV. AI-Readiness | PASS — clean relational schema stores data in structured form; no AI features this slice; nothing precludes later on-demand context use. |
| V. History & Integrity | PASS — members and areas use soft-archive (`archived_at`), never hard-deleted; values retained as-was. |
| VI. Calendar-Anchored Recurrence Invariant | N/A — no recurrence in Slice 0. |
| VII. Simple by Default | PASS — property profile is nearly all-optional; minimal required fields elsewhere. |
| VIII. Money & Units | N/A — no costs/priorities in Slice 0; NOK and enum conventions honored in later slices. |
| IX. Product Boundaries | PASS — one household/house/property; web app, desktop-first; stack chosen here per constitution (tech decisions belong at plan time). |
| X. Engineering Discipline | PASS — automated tests for auth, recovery, archive integrity, and backup/restore; scope limited to Slice 0. |
| XI. Minimal, Elegant, Modern Design | PASS — small design-token CSS system, uncluttered templates, no dated widgets. |

**Result**: PASS — no violations; Complexity Tracking not required. Re-checked after Phase 1 design (see data-model and contracts): still PASS — the schema uses soft-archive and introduces no additional projects or patterns beyond what the requirements need.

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
├── app.py                 # Starlette app factory, route registration, middleware (sessions, CSRF, auth)
├── config.py              # env-driven settings: DB path, session secret, object-storage creds/region
├── db.py                  # aiosqlite connection helpers + migration runner
├── migrations/            # forward SQL migrations (0001_init.sql, ...)
├── auth/
│   ├── service.py         # password + recovery-code hashing, sessions, idle timeout, lockout
│   └── routes.py          # /setup, /login, /logout, /reset, recovery-code regenerate
├── household/
│   ├── service.py         # member create/edit/archive
│   └── routes.py
├── property/
│   ├── profile_service.py # single property profile
│   ├── profile_routes.py
│   ├── areas_service.py   # seeded + custom areas, archive
│   └── areas_routes.py
├── attachments/
│   ├── service.py         # type/size validation, object-storage put/get
│   └── routes.py
├── audit.py               # security/observability event log
├── i18n/nn.py             # Nynorsk user-facing strings
├── templates/             # Jinja2 (Nynorsk): base + auth/property/household
└── static/
    ├── css/tokens.css     # design-token CSS system
    └── js/

tests/
├── unit/                  # services: hashing, validation, archive rules
├── integration/           # routes end-to-end via httpx ASGI client
└── conftest.py            # tmp SQLite + fake object storage fixtures

# ops / deploy (repository root)
Dockerfile
fly.toml
litestream.yml               # SQLite replication + 30-day retention config
```

**Structure Decision**: Single server-rendered web application (no separate frontend build). All application code lives under `src/home/`, organized by capability (auth, household, property, attachments) with Jinja templates and static assets in-app. Operational backup/deploy files (`Dockerfile`, `fly.toml`, `litestream.yml`) live at the repository root. This matches the minimal, single-deployable design and the constitution's simplicity principle.

## Complexity Tracking

No constitution violations; no entries required.
