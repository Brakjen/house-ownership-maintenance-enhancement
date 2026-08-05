# Slice 6 — Knowledge & skills library

**Goal:** a fully manageable library of reusable, folder-based knowledge and
skills about house and property maintenance and development, structured so a
future AI assistant can load it on demand.

**Draws from** [`../scope.md`](../scope.md): §21.4 (knowledge and skills
library), §20 (backup), §21 (AI-native direction).
**Inherits** all [cross-cutting principles](constitution-inputs.md).
**Depends on:** Slice 0 (auth, storage, attachments, backup).

## What & why

General, reusable domain knowledge — distinct from property-specific documents
(Slice 3). The library and its structure ship now so knowledge can be authored
and organized from the start; the AI that *uses* it comes later. Everything is
designed to remain easily AI-compatible.

## User stories

**P1**
- I can **create, read, update, and delete skills**, each stored as a
  self-contained folder with a primary `SKILL.md`.
- I can **add, replace, and remove reference materials** for a skill (supporting
  instructions, checklists, diagrams, images, documents) — e.g. a brick-wall
  skill referencing separate drywall instructions.
- I can **organize** skills by category and relevant property area or job type.
- I can **search and browse** the library.
- The library (all skill folders and references) is **included in backup**.

**P2**
- The storage/model is arranged for **on-demand loading** — only relevant skills
  are retrieved as context — so it is ready for future AI use.
- I can import reference content as **PDF or Markdown** files.

**P3**
- I can tag skills for Norwegian building standards (e.g., TEK) and keep such
  references alongside a skill.

## Explicitly out of scope

- **Any AI use or automation** of skills — the library provides knowledge and
  context only, not automation (§21.4.1); AI consumption is a later phase (§23,
  §24).
- Automated execution of a skill against the property.

## Clarified decisions

- **Skills are knowledge/context, not automation** (A4).
- **Folder + `SKILL.md` + optional references, loaded on demand** (A2).
- Content sources: own writing, company/manufacturer PDFs/Markdown, freely
  available third-party material for private non-commercial use (A3).
- **Norway-specific**, may reference TEK and similar (A6).
- Skill content authored in **English**; UI remains Nynorsk (C11).
- **Full CRUD in scope** (A5).

## Success signals

- Skills can be created, edited, organized, searched, and deleted as folders.
- Reference files can be attached and retrieved per skill.
- The library is backed up and structured for future on-demand AI use.
