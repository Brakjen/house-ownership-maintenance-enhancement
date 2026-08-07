-- Maintenance domain for HOME Slice 1.
-- See specs/002-maintenance-core/data-model.md for field-level documentation.

CREATE TABLE IF NOT EXISTS maintenance_definition (
    id                      INTEGER PRIMARY KEY AUTOINCREMENT,
    title                   TEXT    NOT NULL,
    area_id                 INTEGER REFERENCES property_area(id),
    interval_kind           TEXT    NOT NULL,
    interval_n              INTEGER,
    anchor_date             TEXT    NOT NULL,
    duration_amount         INTEGER,
    duration_unit           TEXT,
    priority                TEXT,
    estimated_cost_ore      INTEGER,
    instructions            TEXT,
    responsible_member_id   INTEGER REFERENCES household_member(id),
    related_equipment       TEXT,
    notes                   TEXT,
    archived_at             TEXT,
    created_at              TEXT    NOT NULL,
    updated_at              TEXT    NOT NULL
);

CREATE TABLE IF NOT EXISTS maintenance_work (
    id                      INTEGER PRIMARY KEY AUTOINCREMENT,
    definition_id           INTEGER REFERENCES maintenance_definition(id),
    title                   TEXT    NOT NULL,
    area_id                 INTEGER REFERENCES property_area(id),
    status                  TEXT    NOT NULL,
    expected_start_date     TEXT,
    duration_amount         INTEGER,
    duration_unit           TEXT,
    priority                TEXT,
    estimated_cost_ore      INTEGER,
    instructions            TEXT,
    responsible_member_id   INTEGER REFERENCES household_member(id),
    related_equipment       TEXT,
    notes                   TEXT,
    completed_at            TEXT,
    actual_cost_ore         INTEGER,
    completed_contractor    TEXT,
    created_at              TEXT    NOT NULL,
    updated_at              TEXT    NOT NULL
);

CREATE TABLE IF NOT EXISTS maintenance_history (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    work_id       INTEGER NOT NULL REFERENCES maintenance_work(id),
    event_type    TEXT    NOT NULL,
    occurred_at   TEXT    NOT NULL,
    old_date      TEXT,
    new_date      TEXT,
    detail        TEXT
);

CREATE INDEX IF NOT EXISTS idx_maint_work_definition ON maintenance_work(definition_id);
CREATE INDEX IF NOT EXISTS idx_maint_work_status ON maintenance_work(status);
CREATE INDEX IF NOT EXISTS idx_maint_history_work ON maintenance_history(work_id);
