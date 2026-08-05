<!--
SYNC IMPACT REPORT
==================
Version change: 1.0.0 → 1.1.0
Rationale: Additive amendment adding one new principle (XI. Minimal, Elegant,
Modern Design) covering visual and UX design. No existing principles were removed
or redefined, so this is a MINOR bump.

Modified principles: (none — existing principles I–X unchanged)
Added principles:
  XI.   Minimal, Elegant, Modern Design

Current principles (post-amendment):
  I.    Proportionate Security & Privacy
  II.   Data Durability
  III.  Localization (Nynorsk UI / English Internals)
  IV.   AI-Readiness (Design Now, AI Later)
  V.    History & Integrity
  VI.   Calendar-Anchored Recurrence Invariant
  VII.  Simple by Default
  VIII. Money & Units
  IX.   Product Boundaries
  X.    Engineering Discipline
  XI.   Minimal, Elegant, Modern Design

Added sections: (none)
Removed sections: (none)

Templates / files requiring review:
  - .specify/templates/plan-template.md — plan must record concrete visual-design
    choices (design system: spacing, type scale, color tokens, reusable
    components) per Principle XI, alongside the existing plan-time decisions
    (backup mechanism, stack/hosting/storage/auth).
  - Slice specs under slices/ — already assume these cross-cutting principles.

Deferred items / TODOs: (none — all placeholders resolved)
-->
# HOME Constitution
<!-- HOME = Home Ownership, Maintenance & Enhancement -->

HOME is a single-household web application for owning, maintaining, and enhancing
one house and property. This constitution defines the non-negotiable principles
that apply to **every** slice and specification. Individual slice briefs do not
repeat these rules; they inherit them.

## Core Principles

### I. Proportionate Security & Privacy

HOME holds personal property data and MUST sit behind a username + password
login; only authenticated access is permitted. The system MUST apply sensible,
proportionate protections: passwords stored only as salted hashes, secure
session handling, transport encryption (HTTPS), and defense against common web
attacks (e.g. injection, CSRF, XSS, broken access control). Security MUST stay
proportionate to a personal single-user tool — enterprise-grade complexity is
explicitly out of scope. There is exactly **one interactive user** (the
homeowner). Household members are data records, NOT accounts, and there are no
separate access roles or permission tiers.

Rationale: The data is private and sensitive, but the threat model is a single
private owner, so protection must be real yet not over-engineered.

### II. Data Durability

All data and uploaded files — documents, attachments, and the knowledge/skills
library — MUST be protected by an automatic, best-practice **daily backup**. No
single browser, device, or local disk may be treated as the only durable copy.
Backups MUST be restorable, and restore capability is part of "done" for any
storage decision. A low-cost approach is preferred. The concrete backup
mechanism is a `/speckit.plan` decision, NOT a scope or specification decision.

Rationale: A homeowner's records accrue value over years; losing them is
unacceptable, and durability must not depend on one fragile copy.

### III. Localization (Nynorsk UI / English Internals)

The user-facing interface MUST be in **Norwegian (Nynorsk)**. Internal code,
identifiers, comments, commit messages, and all **knowledge/skill content** MUST
be in **English**. Displayed strings are separated from code so the two language
domains never bleed into each other.

Rationale: The owner works in Nynorsk; the engineering and future-AI surface
works in English, keeping the codebase and reusable knowledge broadly legible.

### IV. AI-Readiness (Design Now, AI Later)

No AI features ship in the initial product. However, all data and content MUST be
**structured so a future AI assistant can consume it as context**. Knowledge and
skills MUST be stored as **on-demand folders** — a `SKILL.md` plus optional
reference files — loaded only when relevant. Any future AI MUST **propose and
confirm**: it never autonomously modifies property, scheduling, project, or
historical records.

Rationale: Building for AI-readiness now costs little and avoids expensive
restructuring later, while the propose-and-confirm rule keeps the owner in
control.

### V. History & Integrity

History belongs to the property. Completed and skipped work MUST remain part of
the permanent record and stay editable. **Skipped** items MUST be visibly
distinguishable from **completed** ones. Entities referenced by history
(household members, property areas, equipment) MUST be **archived, not
hard-deleted**; history preserves each value as it was at the time the work
occurred.

Rationale: The narrative of what was done to the property is a core asset;
destroying or silently rewriting it would erase that value.

### VI. Calendar-Anchored Recurrence Invariant

Completing a recurring occurrence early or late, or skipping one occurrence,
MUST **never shift the calendar anchor** of future occurrences. Future due dates
are derived from the original anchor, not from when a given occurrence happened
to be completed or skipped.

Rationale: Real-world maintenance (e.g. "service the boiler every October")
stays pinned to the calendar regardless of when the owner actually got to it.

### VII. Simple by Default

Creating a useful item MUST require only minimal information. Richer optional
fields are available but MUST NOT be mandatory unless the item's **current
state** genuinely requires them. Forms and flows default to the smallest viable
input.

Rationale: A tool the owner will actually keep up to date must be fast to use;
mandatory ceremony guarantees stale data.

### VIII. Money & Units

Currency MUST be **NOK**. Priority MUST be one of **Low / Medium / High**.
Durations MUST be expressed as a **meaningful time delta** (e.g. hours, days,
weeks), not an opaque number.

Rationale: A shared, unambiguous vocabulary for money, priority, and time keeps
scheduling, overdue calculation, and reporting consistent across all slices.

### IX. Product Boundaries

The initial product covers exactly **one household, one house, one property**.
Scope and specifications MUST stay **technology-agnostic**: stack, hosting,
storage, and authentication mechanism are all chosen at `/speckit.plan`, never
baked into scope or specs. HOME is a **web app**, primarily used on
desktop/laptop; a phone-friendly layout is a later enhancement, NOT part of the
initial product.

Rationale: A tight, single-property boundary and deferred technology choices keep
the product focused and let implementation decisions stay reversible.

### X. Engineering Discipline

Core behavior — scheduling, recurrence, overdue detection, completion, and backup
— MUST be covered by automated tests. Changes MUST stay minimal and aligned with
the **active delivery slice**; building ahead of the current slice is prohibited.

Rationale: The invariants above (especially recurrence and history) are subtle;
tests protect them, and slice discipline prevents speculative complexity.

### XI. Minimal, Elegant, Modern Design

The interface MUST be minimal, elegant, and modern: calm, uncluttered layouts
with generous whitespace, clear typography, and restrained use of color. The
product MUST use a small, consistent design system — shared spacing, a defined
type scale, color tokens, and reusable components — so screens feel coherent. The
interface MUST NOT adopt a dense or dated "Windows 98" aesthetic: no heavy
chrome, beveled 3D widgets, or visual clutter. The UI SHOULD be content-first and
legible, with smooth, responsive interactions. This principle stays
technology-agnostic — it defines design principles, NOT specific frameworks or
color palettes, which remain `/speckit.plan` decisions.

Rationale: A calm, coherent interface reinforces Principle VII (Simple by
Default) — the tool should feel effortless, not busy — and a small shared design
system keeps every slice visually consistent without over-engineering.

## Delivery Workflow

HOME is built with a **spec-driven, sliced** workflow. `scope.md` is the master
product vision; per-slice briefs live under `slices/` (Spec Kit output belongs in
`specs/`). Work proceeds one slice at a time through the Spec Kit flow:
`/speckit.specify` → `/speckit.clarify` (optional) → `/speckit.plan` →
`/speckit.tasks` → `/speckit.analyze` (optional) → `/speckit.implement`.

Plan-time decisions (per Principles II and IX) — the backup mechanism and the
choice of stack, hosting, storage, and authentication — MUST be recorded in the
slice's `/speckit.plan` output and MUST honor every principle in this document.

## Governance

This constitution supersedes other conventions and ad-hoc practices; where a
slice brief, plan, or task conflicts with it, the constitution wins. Every
specification, plan, and implementation review MUST verify compliance with these
principles, and any deviation MUST be explicitly justified in the relevant plan.

Amendments MUST be made by editing this file, MUST update the version and dates
below, and MUST record the change in the Sync Impact Report comment at the top.
Versioning follows semantic versioning:

- **MAJOR** — backward-incompatible governance changes or the removal/redefinition
  of a principle.
- **MINOR** — a new principle or materially expanded guidance.
- **PATCH** — clarifications, wording, or non-semantic refinements.

**Version**: 1.1.0 | **Ratified**: 2026-08-05 | **Last Amended**: 2026-08-05
