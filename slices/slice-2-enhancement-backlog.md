# Slice 2 — Enhancement & backlog

**Goal:** plan improvement work as projects with subtasks, capture undated ideas
in a wishlist, promote them through a backlog, and see projects on a timeline.

**Draws from** [`../scope.md`](../scope.md): §10.2 (enhancement), §10.3 (wishlist
and backlog), §11 (fields), §12 (projects and subtasks), §14 (status model),
§17 (project timeline / Gantt).
**Inherits** all [cross-cutting principles](constitution-inputs.md).
**Depends on:** Slice 0; Slice 1 (shared work-item model, statuses, completion).

## What & why

Enhancements differ from maintenance: they improve or add to the house, often
starting as a loose idea and maturing into a scheduled project with subtasks and
tracked progress.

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

- **Gantt is project-level only** (C10).
- Money/priority/units per [constitution](constitution-inputs.md) (NOK;
  Low/Medium/High; meaningful duration delta).

## Success signals

- A project with N subtasks shows accurate progress as subtasks are completed.
- A wishlist idea can travel to backlog and become a planned project without
  losing its data.
- Projects appear on a project-level timeline.
