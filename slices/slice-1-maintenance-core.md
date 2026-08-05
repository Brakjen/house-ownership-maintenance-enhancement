# Slice 1 — Maintenance core

**Goal:** create and track one-off and recurring maintenance, complete or skip
occurrences while preserving history, and see what is upcoming or overdue.

**Draws from** [`../scope.md`](../scope.md): §7.2 (calendar anchor), §10.1
(maintenance), §11 (work-item fields), §13 (recurring maintenance), §14 (status
model), §15 (completing work), §17 (upcoming + calendar).
**Inherits** all [cross-cutting principles](constitution-inputs.md).
**Depends on:** Slice 0 (auth, household, property areas, attachments).

## What & why

The heart of the product: dependable, calendar-anchored maintenance. A recurring
**definition** and its individual **occurrences** are separate concepts, and
completing an occurrence early or late never moves future anchors.

## User stories

**P1**
- I can create a **one-off maintenance** item with core fields (title, kind,
  status, property area) and optional scheduling (expected start date, expected
  duration).
- I can create a **recurring maintenance definition** (calendar anchor,
  interval — monthly, every N months, annual, every N years — expected duration,
  and defaults such as description, instructions, priority, estimated cost,
  responsible person, related equipment).
- The system **generates occurrences** from the definition (see decision below),
  each with its own start date, status, completion record, actual cost, notes,
  and attachments.
- I can **complete** an item/occurrence, recording completion date, **required
  actual cost in NOK** (zero allowed), and the person(s) who performed it.
- I can **skip** an item/occurrence; skipped records remain in history and are
  visibly distinguishable from completed ones.
- Work is shown as **overdue** when its **start date + duration** has passed and
  it is neither completed nor skipped.

**P2**
- I can **postpone** work: its expected start date changes, the reschedule is
  recorded in history, and it returns to an active status.
- I can see an **upcoming-work list** and a **calendar view** for maintenance.
- I can change a recurring definition's **frequency**, and existing scheduled
  (not-yet-completed) occurrences update accordingly.

**P3**
- I can add optional planning fields (priority, estimated cost, instructions,
  assigned member, notes, related equipment) on any item.

## Explicitly out of scope (later slices)

- Enhancement projects and subtasks, wishlist/backlog (Slice 2)
- Documents and condition findings (Slice 3)
- Equipment inventory management (Slice 4) — items may *reference* equipment once
  Slice 4 exists
- Consolidated dashboards, notifications, filtered history (Slice 5)

## Clarified decisions

- **Occurrence generation (C4):** support either auto-generating the next
  occurrence on completion **or** a rolling ~5-year horizon; whichever is chosen,
  editing the frequency must update future scheduled occurrences. Seasonal
  recurrence is **not** required.
- **Overdue (C5):** triggered when **start date + duration** has passed.
- **Units (C8):** NOK currency; Low/Medium/High priority; duration as a
  meaningful time delta.
- **Anchor invariant (§7.2):** completing early/late or skipping never shifts
  future anchors.

## Success signals

- A calendar-anchored annual task keeps its anchor after an early/late/skipped
  occurrence.
- Completing work requires an actual cost and a performer; history is preserved
  and editable.
- Overdue and upcoming work are visible and correct.
