# Slice 0 — Foundation & walking skeleton

**Goal:** a deployed, secure, backed-up web app for a single household that can
describe its property and organize it into areas, with a shared attachment
capability that later slices reuse.

**Draws from** [`../scope.md`](../scope.md): §4 (target user), §7 (principles),
§8.1 (household), §8.2 (property profile), §8.3 (property areas), §11.3
(attachments), §20 (data safety).
**Inherits** all [cross-cutting principles](constitution-inputs.md).
**Depends on:** nothing (first slice).

## What & why

Establish the thin end-to-end skeleton: an authenticated web app with reliable
storage and daily backup, holding the household, the property profile, and
customizable property areas. This makes every later slice a matter of adding
capability onto a trustworthy base.

## User stories

**P1**
- As the homeowner, I can log in with a username and password so my property
  data is private and protected.
- I can create and edit the **property profile** (description, address, house
  type, construction year/methods/materials, systems, renovations, notes, etc.),
  with most fields optional.
- I can manage **household members** (create, edit, archive) as records.
- I can view and customize **property areas**, starting from sensible seeded
  defaults (wet rooms, kitchen, living areas, bedrooms, exterior, roof/drainage,
  foundation, technical systems, garage/storage, garden/grounds, general).
- The system performs an **automatic daily backup** of all data and uploaded
  files and can be **restored** from a backup.

**P2**
- I can attach files and photos to records through a **shared attachment
  mechanism** introduced in this slice.
- The interface is presented in **Norwegian (Nynorsk)**.

**P3**
- I can edit seeded area names or add my own areas freely.

## Explicitly out of scope (later slices)

- Any work items, maintenance, or projects (Slice 1–2)
- Document library and condition findings (Slice 3)
- Equipment inventory (Slice 4)
- Consolidated planning views and notifications (Slice 5)
- Knowledge & skills library (Slice 6)
- Multiple properties, access roles, phone-optimized layout

## Clarified decisions

- **Auth required** (C1); single interactive user; members are records only.
- **Daily best-practice backup**, restorable, low-cost; mechanism chosen at
  `/speckit.plan` (C3).
- UI **Nynorsk**, code/content **English** (C11).
- Archive (not hard-delete) for referenced entities (C6).

## Success signals

- A deployed app requiring login.
- Property profile, household members, and property areas persist across
  sessions.
- A daily backup runs and a restore has been demonstrated.
