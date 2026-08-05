# Slice 4 — Equipment inventory

**Goal:** record the tools and equipment available for work, described well
enough that a future AI assistant can tell whether a suitable tool is already
owned.

**Draws from** [`../scope.md`](../scope.md): §16 (equipment inventory).
**Inherits** all [cross-cutting principles](constitution-inputs.md).
**Depends on:** Slice 0. Relations to Slice 1/2 items are optional and only
apply once those slices exist.

## What & why

The inventory describes equipment available for work — not a financial,
warranty, or proof-of-ownership register. Its purpose is practical and
AI-ready: know what you already have.

## User stories

**P1**
- I can create equipment records with the minimum fields: **name, category,
  description** (create, read, update, archive).

**P2**
- I can add optional details: intended uses, capabilities, property area,
  condition, availability, attachments, notes.
- I can relate equipment to maintenance items and projects.

**P3**
- I can browse and filter equipment by category, area, or availability.

## Explicitly out of scope

- Purchase date, receipt storage, warranty management (§16 — not required).
- Any AI matching of tools to jobs (future; data is structured to enable it
  later).

## Clarified decisions

- Equipment data is **structured for future AI use** so an assistant can later
  judge tool suitability (§16.2 / [constitution](constitution-inputs.md) §4).

## Success signals

- Equipment can be recorded with minimal effort and enriched optionally.
- Equipment can be associated with work once maintenance/projects exist.
