-- Initial schema for HOME Slice 0 (Foundation).
-- See specs/001-foundation/data-model.md for field-level documentation.

CREATE TABLE IF NOT EXISTS account (
    id                   INTEGER PRIMARY KEY CHECK (id = 1),
    username             TEXT    NOT NULL UNIQUE,
    password_hash        TEXT    NOT NULL,
    recovery_code_hash   TEXT    NOT NULL,
    failed_login_count   INTEGER NOT NULL DEFAULT 0,
    locked_until         TEXT,
    password_updated_at  TEXT    NOT NULL,
    created_at           TEXT    NOT NULL
);

CREATE TABLE IF NOT EXISTS session (
    id            TEXT PRIMARY KEY,
    created_at    TEXT NOT NULL,
    last_seen_at  TEXT NOT NULL,
    expires_at    TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS household (
    id          INTEGER PRIMARY KEY CHECK (id = 1),
    name        TEXT,
    created_at  TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS household_member (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    name         TEXT NOT NULL,
    relation     TEXT,
    notes        TEXT,
    archived_at  TEXT,
    created_at   TEXT NOT NULL,
    updated_at   TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS property_profile (
    id                      INTEGER PRIMARY KEY CHECK (id = 1),
    description             TEXT,
    address                 TEXT,
    house_type              TEXT,
    construction_year       INTEGER,
    construction_methods    TEXT,
    construction_materials  TEXT,
    roof                    TEXT,
    foundation_drainage     TEXT,
    exterior                TEXT,
    heating                 TEXT,
    electrical              TEXT,
    plumbing                TEXT,
    ventilation             TEXT,
    renovations             TEXT,
    known_problems          TEXT,
    notes                   TEXT,
    created_at              TEXT NOT NULL,
    updated_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS property_area (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    name         TEXT NOT NULL,
    is_seeded    INTEGER NOT NULL DEFAULT 0,
    sort_order   INTEGER NOT NULL DEFAULT 0,
    archived_at  TEXT,
    created_at   TEXT NOT NULL,
    updated_at   TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS attachment (
    id                 INTEGER PRIMARY KEY AUTOINCREMENT,
    owner_type         TEXT NOT NULL,
    owner_id           INTEGER NOT NULL,
    original_filename  TEXT NOT NULL,
    content_type       TEXT NOT NULL,
    size_bytes         INTEGER NOT NULL,
    storage_key        TEXT NOT NULL,
    created_at         TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS audit_event (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    event_type   TEXT NOT NULL,
    occurred_at  TEXT NOT NULL,
    detail       TEXT
);
