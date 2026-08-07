# Slice 2 — Enhancement & backlog

**Goal:** plan improvement work as projects with subtasks, capture undated ideas
in a wishlist, promote them through a backlog, and see projects on a timeline.

**Draws from** [`../scope.md`](../scope.md): §10.2 (enhancement), §10.3 (wishlist
and backlog), §11 (fields), §12 (projects and subtasks), §14 (status model),
§17 (project timeline / Gantt).
**Inherits** all [cross-cutting principles](constitution-inputs.md).
**Depends on:** Slice 0; Slice 1 — which delivered the **unified `work_item`
core** (a `kind` discriminator, shared `work_history`, shared attachments) via
design Option C1. Enhancement is `work_item` rows with `kind = 'enhancement'`,
**not** a separate work table.

## What & why

Enhancements differ from maintenance: they improve or add to the house, often
starting as a loose idea and maturing into a scheduled project with subtasks and
tracked progress.

## How enhancement maps onto the work-item core (Option C1)

Enhancement **reuses** the Slice 1 `work_item` table rather than a parallel one:

- **`kind = 'enhancement'`** distinguishes enhancement rows from maintenance
  rows; both share `work_item`, `work_history`, and the shared attachment
  mechanism.
- **Wishlist and backlog are statuses, not separate tables.** An enhancement
  item's `status` moves `wishlist → backlog → planned → in_progress →
  completed` (and may be `skipped`). Maintenance keeps its own set
  (`unscheduled/planned/in_progress/completed/skipped`); the allowed status
  values are **scoped by `kind`**.
- **Projects and subtasks.** A project is a `work_item` (`kind='enhancement'`);
  subtasks are a **lightweight satellite** (title + completion + order only, no
  independent scheduling), from which progress = completed ÷ total is derived.
  Recurrence (`maintenance_definition`) does **not** apply to enhancement.
- **Reclassification** between maintenance and enhancement is a **`kind` change
  on the same row** (with a status remap, e.g. `unscheduled ↔ backlog`), so the
  ambiguous "one-off, unscheduled, committed task" can move without data loss.
- Shared reads (upcoming, calendar, and the Slice 5 planner) query `work_item`
  with a `kind` facet.

## User stories

**P1**
- I can create an **enhancement project** with description, dates, estimated
  cost, instructions, notes, attachments, assigned members, and related items.
- I can add **subtasks** to a project, complete them independently, and see
  **progress** computed as completed subtasks ÷ total subtasks.
- I can create **wishlist** items (no start date required) with description,
  estimated cost, priority, attachments, and notes.
- I can create **backlog** items (accepted work, not yet scheduled).
- I can promote an item along **wishlist → backlog → planned project**.

**P2**
- I can view enhancement projects on a **project-level timeline / Gantt** view.
- I can **complete or skip** a project, recording actual cost in NOK on
  completion, with history preserved.

**P3**
- I can reorder or reprioritize wishlist and backlog items.

## Explicitly out of scope (later slices / decisions)

- **Subtask-level scheduling** — the timeline is **project-level only** (C10);
  subtasks carry only completion state.
- Formal project milestones (out of scope per §12).
- Documents, equipment, consolidated dashboards, notifications (later slices).

## Clarified decisions

- **Unified work-item model (Option C1).** Enhancement builds on the shared
  `work_item` + `kind` core delivered in Slice 1 (migration
  `0003_work_item.sql`); there is **no** separate enhancement work table.
- **Status is `kind`-scoped.** Enhancement = {`wishlist`, `backlog`, `planned`,
  `in_progress`, `completed`, `skipped`}; maintenance keeps {`unscheduled`,
  `planned`, `in_progress`, `completed`, `skipped`}. `wishlist`/`backlog` are
  statuses on `work_item`, not new tables.
- **Subtasks are a lightweight satellite** (completion + order only; no
  per-subtask scheduling). Project progress = completed ÷ total.
- **Reclassification = `kind` flip** on the same row (with a status remap).
- **Reuse shared plumbing** — `work_history` and the shared attachment UI —
  rather than duplicating it per kind.
- **Gantt is project-level only** (C10).
- Money/priority/units per [constitution](constitution-inputs.md) (NOK;
  Low/Medium/High; meaningful duration delta).

## Open questions for `/speckit.clarify`

- Should declined wishlist/backlog items use `skipped`, or a distinct
  `abandoned`/`dropped` state?
- Exact **status remap** when reclassifying maintenance ↔ enhancement
  (e.g. `unscheduled ↔ backlog`, `planned ↔ planned`).
- Subtask storage shape (satellite table vs. child `work_item` rows) — a
  `/speckit.plan` detail, but confirm the lightweight-satellite intent.
- Whether a completed enhancement project may **spawn recurring maintenance**
  (a link to a `maintenance_definition`) in this slice or later.

## Success signals

- A project with N subtasks shows accurate progress as subtasks are completed.
- A wishlist idea can travel to backlog and become a planned project without
  losing its data.
- Projects appear on a project-level timeline.
