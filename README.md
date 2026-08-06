# HOME — Home Ownership, Maintenance & Enhancement

A personal, single-household web app for organizing the maintenance and
improvement of a house and property. This repository currently implements
**Slice 0 (Foundation)**: a secure, backed-up app with the property profile,
household members, customizable areas, and shared file attachments.

- Product vision: [scope.md](scope.md)
- Delivery slices: [slices/](slices/)
- Governing principles: [.specify/memory/constitution.md](.specify/memory/constitution.md)
- Slice 0 spec & plan: [specs/001-foundation/](specs/001-foundation/)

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
