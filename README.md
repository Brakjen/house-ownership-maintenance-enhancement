# HOME — Home Ownership, Maintenance & Enhancement

A personal, single-household web app for organizing the maintenance and
improvement of a house and property. This repository implements **Slice 0
(Foundation)** — a secure, backed-up app with the property profile, household
members, customizable areas, and shared file attachments — and **Slice 1
(Maintenance core)**: one-off and recurring maintenance with completion, skip,
overdue, postpone, an upcoming list, and a month calendar.

- Product vision: [scope.md](scope.md)
- Delivery slices: [slices/](slices/)
- Governing principles: [.specify/memory/constitution.md](.specify/memory/constitution.md)
- Slice 0 spec & plan: [specs/001-foundation/](specs/001-foundation/)
- Slice 1 spec & plan: [specs/002-maintenance-core/](specs/002-maintenance-core/)

## Tech stack

Python 3.12 · Starlette · SQLite (aiosqlite) · Jinja2 templates (Nynorsk) ·
argon2 auth with server-side sessions · Litestream for backups · pytest.
The interface is in Norwegian (Nynorsk); code and tests are in English.

## Develop

Requires [uv](https://docs.astral.sh/uv/).

```bash
uv sync --extra dev                       # install dependencies
uv run uvicorn home.app:app --reload      # run at http://127.0.0.1:8000 (start at /setup)
uv run pytest                             # run the test suite
uv run ruff check src tests               # lint
```

On first run, open `/setup` to create the single homeowner account and **save
the recovery code shown once**.

## Maintenance

The maintenance area lives at `/maintenance`:

- **One-off tasks** and **recurring plans**. A recurring plan is anchored to a
  calendar date; its occurrences are pre-generated through the end of next
  calendar year, and the anchor never drifts when an occurrence is completed
  late or skipped.
- Each work item can be **started**, **completed** (recording actual cost in NOK
  and a responsible household member), **skipped**, **postponed**, or
  **reopened**; every change is kept in the item's history.
- **Overdue** work (start + duration in the past, not finished) is highlighted.
- Views: the **overview** (plans + one-off tasks), an **upcoming** list, and a
  month **calendar** (`/maintenance/upcoming`, `/maintenance/calendar`).
- Editing a recurring plan propagates its details to future occurrences;
  changing the interval re-cadences future occurrences while completed and
  skipped history is preserved.

## Backup & restore

The database is continuously replicated by Litestream in production (see
[litestream.yml](litestream.yml)). A local backup/restore utility is also
available:

```bash
uv run python -m home.backup create ./backups/latest
uv run python -m home.backup restore ./backups/latest
```

## Deploy (Fly.io)

Configuration lives in [fly.toml](fly.toml) and [Dockerfile](Dockerfile).
Set secrets before first deploy:

```bash
fly secrets set HOME_SESSION_SECRET=... \
  S3_ENDPOINT=... S3_REGION=... S3_BUCKET=... S3_ACCESS_KEY=... S3_SECRET_KEY=...
fly deploy
```

## Configuration

Key environment variables (local defaults in parentheses):

| Variable | Purpose |
|----------|---------|
| `HOME_DB_PATH` (`data/home.db`) | SQLite database path |
| `HOME_ATTACHMENTS_DIR` (`data/attachments`) | Uploaded files directory |
| `HOME_SESSION_SECRET` | Cookie signing secret (set in production) |
| `HOME_SESSION_IDLE_MINUTES` (`45`) | Session idle timeout |
| `HOME_SECURE_COOKIES` (`0` dev / `1` prod) | Mark cookies Secure |
| `S3_*` | Object storage for attachments and Litestream |
