# Quickstart & Validation: Foundation & Walking Skeleton

A runnable guide to set up, run, and **validate** Slice 0 end-to-end. It proves
the feature works against the spec's user stories and success criteria. It does
not contain implementation code — see [data-model.md](data-model.md) and
[contracts/http-interface.md](contracts/http-interface.md) for details.

## Prerequisites

- Python 3.12 and [uv](https://docs.astral.sh/uv/)
- An S3-compatible object-storage bucket in an **EU region** + access credentials
- [Litestream](https://litestream.io/) installed (for the backup/restore drill)
- Fly.io CLI (only for deployment; local validation does not require it)

## Configuration (environment variables)

Set these before running (values are examples/placeholders):

- `HOME_DB_PATH` — path to the SQLite file (e.g., `./data/home.db`)
- `HOME_SESSION_SECRET` — random secret for signed session cookies
- `HOME_SESSION_IDLE_MINUTES` — idle timeout (e.g., `45`)
- `S3_ENDPOINT`, `S3_REGION` (EU), `S3_BUCKET`, `S3_ACCESS_KEY`, `S3_SECRET_KEY`
- Litestream reads the same bucket via `litestream.yml` (30-day retention)

## Setup & run

```bash
uv sync                       # install dependencies
uv run python -m home.db migrate   # apply forward SQL migrations
uv run uvicorn home.app:app --reload   # start the app (http://127.0.0.1:8000)
```

## Automated tests

```bash
uv run pytest                 # unit + integration tests
```

Expected: tests cover auth (login/lockout), recovery-code reset, archive
integrity (members/areas retained), attachment type/size validation, and a
backup/restore check — all passing (Constitution X).

## Manual validation scenarios

Each scenario maps to a user story (US) and success criteria (SC).

1. **Auth gate (US1 / SC-001)**: with no session, open `/` → redirected to `/login`. Open any protected route → redirected. ✅ when unauthenticated access is always blocked.
2. **First-run setup (US1 / SC-002)**: open `/setup`, create the account, and **save the recovery code shown once**. ✅ when setup completes in under ~5 minutes and the recovery code is displayed exactly once.
3. **Recovery (US1 / SC-008)**: sign out, go to `/reset`, enter username + the saved recovery code + a new password → sign in with the new password succeeds. ✅ when recovery restores access.
4. **Session idle timeout (US1 / FR-029)**: sign in, stay idle past the configured window, then act → redirected to `/login`. ✅ when the session expires as configured.
5. **Property profile (US2 / SC-003)**: at `/property`, save a profile with only a short description; restart the app; the profile persists. Add more fields; they persist. ✅ when a minimal profile is valid and durable.
6. **Household members (US3)**: add a member, edit the name, archive it. The archived member is retained and marked archived (not deleted). ✅ when archive preserves history.
7. **Property areas (US4)**: after setup, `/areas` shows seeded defaults; rename one, add one, archive one — all persist; archived areas retained. ✅ when defaults exist and customization works.
8. **Attachments (US6 / SC-007)**: attach a JPEG and a PDF to a record (retrievable via `/attachments/{id}`); attempt a 30 MB file and a `.exe` → both rejected with a clear Nynorsk message. ✅ when valid files store and invalid ones are rejected.
9. **Backup & restore drill (US5 / SC-004, SC-005, SC-009)**:
   - Confirm Litestream is replicating to EU object storage (a backup exists without user action).
   - Simulate loss: stop the app, delete the local SQLite file, then `litestream restore` it.
   - Restart and verify all records **and** attachments are present, losing at most ~24h of changes; confirm the retention config preserves ~30 daily restore points (list generations) and that a restore from a point older than yesterday also succeeds. ✅ when a full restore recovers data and files.
10. **Nynorsk interface (US7 / SC-006)**: navigate the primary screens — labels, buttons, and messages are in Nynorsk. ✅ when all primary screens are Nynorsk.

## Deployment (reference)

Deploy the container to Fly.io with a small volume for the live SQLite file and a
Litestream sidecar; point Litestream and attachment storage at the EU bucket. TLS
is provided by Fly.io. Detailed deploy steps belong to the implementation tasks.

## Done when

All ten validation scenarios pass and the automated test suite is green.
