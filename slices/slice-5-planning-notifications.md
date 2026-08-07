# Slice 5 — Planning surfaces & notifications

**Goal:** bring everything together into consolidated planning views, in-app
notifications, and a filterable history.

**Draws from** [`../scope.md`](../scope.md): §14.3 (overdue), §17 (planning and
visualization, filters), §18 (in-app notifications), §19 (history and
traceability).
**Inherits** all [cross-cutting principles](constitution-inputs.md).
**Depends on:** Slices 1, 2, 3, 4 (there must be work, projects, documents, and
equipment to surface).

## What & why

Once the data exists, the homeowner needs a clear operational picture: what is
upcoming, active, overdue, or unscheduled; a history of what happened; and
in-app nudges — all filterable across meaningful dimensions.

## User stories

**P1**
- I can see a **consolidated dashboard** of upcoming, active, overdue, and
  unscheduled work across maintenance and enhancement.
- I can see **one unified calendar** of dated work across all kinds — a single
  calendar, **not** a per-domain one.
- I can see a **completed-work history** view.
- I get **in-app notifications and indicators** for upcoming work, work starting
  soon, overdue work, active projects, and recurring occurrences needing
  attention.

**P2**
- I can **filter and organize** every planning surface (dashboard, calendar,
  history) across dimensions: maintenance vs enhancement (kind),
  **label/category**, property area, status, date, assigned member, priority.
- History shows reschedules, completions, skips, costs, performers, and links to
  documents and findings.

**P3**
- I can save or reuse common filter combinations.

## Explicitly out of scope

- **External notifications** (phone, email, browser), calendar feeds/sync — all
  future (§18, §23).
- The **3D maintenance-horizon** visualization — future (§17.1, §23).

## Clarified decisions

- **One global calendar.** There is a single calendar across all work kinds,
  filterable by kind/label/area/status/date/member/priority — not a per-domain
  calendar. The maintenance-only calendar shipped in **Slice 1 (US7)** is
  **interim**: it is subsumed here and becomes a filtered (`kind=maintenance`)
  view of the unified calendar. All work is one `work_item` table (Option C1),
  so the unified calendar is a single query with facets.
- Overdue is **computed** (start + duration passed), not a stored status
  (C5, §14.3).
- Notifications are **in-app only** in the initial product (§18).

## Success signals

- One place shows upcoming/active/overdue/unscheduled work accurately.
- Filters produce correct subsets across the listed dimensions.
- In-app indicators fire for overdue and soon-to-start work.
