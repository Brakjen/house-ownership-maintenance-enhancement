# Phase 1 Data Model: Foundation & Walking Skeleton

Conceptual data model for Slice 0. Types are described logically (SQLite affinity
in parentheses where useful). All timestamps are UTC ISO-8601. "Soft-archive"
means setting `archived_at` rather than deleting the row (Constitution V).

## Entities

### account (singleton — exactly one row)

| Field | Type | Notes |
|-------|------|-------|
| id | integer PK | Always 1; app enforces a single account. |
| username | text, unique, not null | Non-empty. |
| password_hash | text, not null | argon2 hash; never stored in plaintext (FR-003). |
| recovery_code_hash | text, not null | argon2 hash of the recovery code (FR-026/FR-028). |
| failed_login_count | integer, default 0 | Reset on success; drives lockout (FR-005). |
| locked_until | timestamp, nullable | Set when the failure threshold is exceeded. |
| password_updated_at | timestamp | Updated on password/reset change. |
| created_at | timestamp | Set at first-run setup. |

**Rules**: exactly one account exists; password meets a minimum length (app-layer); the plaintext recovery code is shown once at setup and never persisted; regeneration replaces `recovery_code_hash`.

### session

| Field | Type | Notes |
|-------|------|-------|
| id | text PK | Random token; stored in a signed cookie. |
| created_at | timestamp | |
| last_seen_at | timestamp | Updated on each authenticated request. |
| expires_at | timestamp | `last_seen_at` + idle window (~30–60 min) (FR-029). |

**Rules**: a session is valid only while not expired; each request refreshes `last_seen_at`/`expires_at`; sign-out deletes the row; expired sessions are rejected and cleaned up.

### household (singleton)

| Field | Type | Notes |
|-------|------|-------|
| id | integer PK | Always 1. |
| name | text, nullable | Optional label for the household. |
| created_at | timestamp | |

**Rules**: single household (Constitution IX). Present for clarity and future use; members belong to it implicitly.

### household_member

| Field | Type | Notes |
|-------|------|-------|
| id | integer PK | |
| name | text, not null | Non-empty. |
| relation | text, nullable | e.g., spouse; optional. |
| notes | text, nullable | Optional. |
| archived_at | timestamp, nullable | Soft-archive marker. |
| created_at | timestamp | |
| updated_at | timestamp | |

**Rules**: create/edit/archive supported (FR-012); archived members are retained, never hard-deleted (FR-013), and remain valid for later references.

### property_profile (singleton)

| Field | Type | Notes |
|-------|------|-------|
| id | integer PK | Always 1. |
| description | text, nullable | |
| address | text, nullable | |
| house_type | text, nullable | |
| construction_year | integer, nullable | |
| construction_methods | text, nullable | |
| construction_materials | text, nullable | |
| roof | text, nullable | |
| foundation_drainage | text, nullable | |
| exterior | text, nullable | |
| heating | text, nullable | |
| electrical | text, nullable | |
| plumbing | text, nullable | |
| ventilation | text, nullable | |
| renovations | text, nullable | |
| known_problems | text, nullable | |
| notes | text, nullable | |
| created_at | timestamp | |
| updated_at | timestamp | |

**Rules**: exactly one profile; every descriptive field is optional so a profile with minimal information is valid (FR-008…FR-010); persists across sessions (FR-011). Fields map to scope §8.2; explicit columns keep the data structured for future AI use (Constitution IV).

### property_area

| Field | Type | Notes |
|-------|------|-------|
| id | integer PK | |
| name | text, not null | Non-empty. |
| is_seeded | boolean, default false | True for defaults created at setup. |
| sort_order | integer | Display ordering. |
| archived_at | timestamp, nullable | Soft-archive marker. |
| created_at | timestamp | |
| updated_at | timestamp | |

**Rules**: sensible defaults are seeded at setup (FR-014); rename/add/archive supported (FR-015); archived areas are retained, never hard-deleted (FR-016).

### attachment (shared, polymorphic)

| Field | Type | Notes |
|-------|------|-------|
| id | integer PK | |
| owner_type | text | One of `property_profile`, `household_member`, `property_area`. |
| owner_id | integer | References the owning row. |
| original_filename | text | As uploaded. |
| content_type | text | Must be an allowed type (see rules). |
| size_bytes | integer | Must be ≤ 26,214,400 (25 MB). |
| storage_key | text | Key in object storage. |
| created_at | timestamp | |

**Rules**: allowed content types are `image/jpeg`, `image/png`, `image/heic`, `image/webp`, `application/pdf`; type and size are validated **before** storing, otherwise rejected with a clear message (FR-018); the file is streamed to object storage; attachments are included in backups via object-storage durability/retention (FR-019). The shared design lets later slices attach to their own records.

### audit_event (observability / security log)

| Field | Type | Notes |
|-------|------|-------|
| id | integer PK | |
| event_type | text | login_success, login_failure, lockout, password_reset, recovery_used, backup_completed, restore_performed. |
| occurred_at | timestamp | |
| detail | text, nullable | Non-sensitive context (never credentials). |

**Rules**: append-only; supports security visibility and the "trust it works" expectation for backup/restore. Backups themselves are operational (Litestream); their success/restore is recorded here rather than as a data table.

## Relationships

- `account` and `session` support authentication (one account; zero or more active sessions — practically one at a time).
- `household` (singleton) conceptually owns `household_member` rows.
- `property_profile` (singleton) and `property_area` describe the single property.
- `attachment` links to exactly one of `property_profile`, `household_member`, or `property_area` via (`owner_type`, `owner_id`).
- `audit_event` is independent and append-only.

## State transitions

- **Member / Area**: `active` → `archived` (set `archived_at`); may be un-archived (clear `archived_at`). Never hard-deleted.
- **Account**: created at first-run setup → password can be reset via recovery code → recovery code can be regenerated (hash replaced). Repeated failed sign-ins set `locked_until`; a successful sign-in clears `failed_login_count`.
- **Session**: `active` until idle `expires_at` passes or sign-out deletes it.

## Validation summary

- Single-row invariants: `account`, `household`, `property_profile` each have exactly one row.
- `username`, `household_member.name`, `property_area.name` are non-empty.
- Attachment `content_type` ∈ allowed set and `size_bytes` ≤ 25 MB.
- Password is at least 12 characters; recovery code is 24 random base32 characters (~120 bits), shown once.

## Migrations

Forward-only SQL migrations under `src/home/migrations/` (e.g., `0001_init.sql`),
applied by the `db.py` migration runner at startup. Seeding of default property
areas happens during first-run setup, not in the schema migration.
