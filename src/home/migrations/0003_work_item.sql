-- Unify the maintenance storage into a shared work-item core (design Option C1).
--
-- scope.md §11.1 defines every work item with a "kind: maintenance or
-- enhancement". This migration generalizes the Slice 1 tables so enhancement
-- (Slice 2) reuses the same core, history, and attachments, and the planning
-- surface (Slice 5) reads one table. Recurrence stays a maintenance-only
-- satellite (maintenance_definition); enhancement satellites arrive in Slice 2.
--
-- SQLite's ALTER TABLE ... RENAME TO automatically updates foreign-key
-- references (work_history.work_id) and index associations for the renamed
-- tables, so the existing indexes carry over.

ALTER TABLE maintenance_work RENAME TO work_item;
ALTER TABLE work_item ADD COLUMN kind TEXT NOT NULL DEFAULT 'maintenance';

ALTER TABLE maintenance_history RENAME TO work_history;

-- Attachments reference their owner by a logical type name; move existing
-- maintenance attachments onto the unified work_item type.
UPDATE attachment SET owner_type = 'work_item' WHERE owner_type = 'maintenance_work';

CREATE INDEX IF NOT EXISTS idx_work_item_kind ON work_item(kind);
