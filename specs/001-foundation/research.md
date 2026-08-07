# Phase 0 Research: Foundation & Walking Skeleton

Decisions that resolve the Technical Context for Slice 0. Each entry records the
choice, why it was chosen, and the main alternatives considered. All choices
honor the HOME constitution (proportionate security, low-cost durability,
Nynorsk UI / English code, AI-readiness, simplicity).

## 1. Backend framework — Starlette (Python 3.12)

- **Decision**: Server-rendered app on Starlette + Uvicorn.
- **Rationale**: Minimal, async, unopinionated; ideal for a small single-user app; matches the owner's existing experience; low overhead supports the low-cost goal.
- **Alternatives**: FastAPI (adds API/validation machinery not needed for a server-rendered app); Flask (sync, would need extra async handling for uploads/storage); Django (batteries-included but far heavier than this slice warrants).

## 2. Structured storage — SQLite via aiosqlite

- **Decision**: SQLite as the single relational store, accessed with aiosqlite.
- **Rationale**: One household, one property, single user — a single-file embedded database is the simplest, cheapest, and most reliable option; trivial to back up and restore; excellent fit for the durability requirement when paired with Litestream.
- **Alternatives**: PostgreSQL (operationally heavier and costlier for a single-user app; unnecessary concurrency); document stores (relational data here is naturally tabular and benefits from integrity constraints).

## 3. Backups — Litestream replication + object-storage retention (30 days)

- **Decision**: Litestream continuously replicates the SQLite database to EU object storage; retention configured for 30 days. Attachments live in the same object storage, which provides its own durability and lifecycle retention. A restore drill is part of the quickstart.
- **Rationale**: Directly satisfies FR-020…FR-023 and SC-004/005/009 — automatic, daily-or-better, durable off-device, restorable, ≤24h RPO, 30-day window — at negligible cost. Litestream is purpose-built for SQLite and needs no application code.
- **Alternatives**: Periodic `sqlite3 .backup` uploaded by cron (works but coarser RPO and more custom scripting); Fly volume snapshots (device/provider-bound, less portable, does not cover attachments); managed Postgres backups (only relevant if we had chosen Postgres).

## 4. Attachment storage — S3-compatible object storage (EU region)

- **Decision**: Store uploaded files in S3-compatible object storage in an EU region; keep only metadata + storage key in SQLite. Enable **object versioning with a 30-day non-current-version lifecycle** on the attachments bucket so deleted or overwritten files are recoverable within the same 30-day window as the database.
- **Rationale**: Durable, cheap, off-device, and independently backed up; keeps the database small; EU region keeps Norwegian personal data within the EU/EEA (addresses the deferred data-residency question cheaply). Validate content type and size before storing (FR-018).
- **Alternatives**: Store files on the Fly volume (not durable enough on its own and not off-device); store blobs in SQLite (bloats the DB and its replication stream).

## 5. Authentication & sessions

- **Decision**: Username + password with argon2 hashing; server-side sessions keyed by a random token in a signed cookie; idle timeout of ~30–60 minutes; throttling then temporary lockout after repeated failures; CSRF tokens on state-changing forms; TLS terminated by Fly.io.
- **Rationale**: Proportionate to a single-user personal app (Constitution I); server-side sessions make idle expiry and revocation reliable (FR-029); argon2 is a current best-practice password hash.
- **Alternatives**: JWT/stateless sessions (harder to expire/revoke, unnecessary here); third-party/OAuth identity (overkill for one self-hosted user); MFA (explicitly out of scope for this slice).
- **Parameters**: minimum password length 12; lock the account after 10 consecutive failed sign-ins for 15 minutes (counter resets on success); session idle timeout 45 minutes (within the spec's 30–60 min range).

## 6. Account recovery — recovery code

- **Decision**: Generate a high-entropy recovery code at first-run setup, display it once, and store only its argon2 hash. Resetting the password requires the valid code; the homeowner can regenerate it (invalidating the old one).
- **Rationale**: Implements FR-026…FR-028 and SC-008 with no email dependency (matches the owner's choice to store it in a password manager) and keeps hosting cheap.
- **Alternatives**: Email-based reset (adds an email provider dependency and cost); security questions (weak); operator-only reset (poor UX, requires server access).
- **Parameters**: recovery code is 24 random base32 characters (~120 bits of entropy), shown once at setup.

## 7. Localization — Nynorsk via centralized strings

- **Decision**: All user-facing text in Nynorsk, sourced from a single strings module and rendered through Jinja; code and identifiers in English.
- **Rationale**: One language now; a centralized string table keeps wording consistent and leaves a clean seam for future languages without adding tooling weight.
- **Alternatives**: gettext/.po tooling (more machinery than a single-language app needs now); inline hardcoded strings (inconsistent, hard to review).

## 8. UI approach — server-rendered templates + design tokens

- **Decision**: Jinja2 templates with a small CSS design-token system (spacing, type scale, color tokens) and minimal vanilla JS.
- **Rationale**: Satisfies the minimal/elegant/modern design principle (Constitution XI) with the least complexity; no build pipeline; fast pages.
- **Alternatives**: SPA framework (React/Vue) — unnecessary complexity and build tooling for a mostly form-driven single-user app.

## 9. Testing — pytest + pytest-asyncio + httpx

- **Decision**: Unit tests for services (hashing, validation, archive rules) and integration tests for routes via the httpx ASGI transport; fixtures use a temporary SQLite database and a fake/local object store.
- **Rationale**: Constitution X requires automated tests for core behavior (auth, recovery, archive, backup/restore); this toolchain is standard and fast.
- **Alternatives**: Heavier end-to-end browser tests (valuable later, but overkill for Slice 0 core logic).

## 10. Hosting — Fly.io

- **Decision**: Deploy as a single container on Fly.io with a small volume for the live SQLite file and a Litestream sidecar; object storage in an EU region.
- **Rationale**: Low-cost, simple, familiar; supports the always-on process Litestream needs; TLS included.
- **Alternatives**: Traditional VPS (more manual ops); serverless/edge (awkward for a long-lived SQLite + Litestream process).

## Resolved deferred items (from clarify)

- **Data residency**: object storage and backups pinned to an EU region → Norwegian personal data stays in the EU/EEA.
- **Observability**: a lightweight audit/security event log (sign-in success/failure, lockout, password reset, recovery-code use, backup completed, restore performed) provides visibility and supports the "trust it works" expectation for backup/restore.

## Remaining NEEDS CLARIFICATION

- None. All Technical Context fields are resolved.
