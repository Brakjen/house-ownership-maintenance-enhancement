# Constitution inputs — cross-cutting principles

Input for `/speckit.constitution`. These principles are durable and apply to
**every** slice, so the individual slice briefs do not repeat them. Source:
[`../scope.md`](../scope.md) §2, §4, §7, §19, §20, §21.

## 1. Security and privacy (important, within reason)

- HOME holds personal property data and must sit behind a **username + password
  login**. Only authenticated access is allowed.
- Apply sensible, proportionate protections: hashed passwords, secure session
  handling, transport encryption (HTTPS), and protection against common web
  attacks. Security is important but should stay proportionate — no
  enterprise-grade complexity.
- There is a **single interactive user** (the homeowner). Household members are
  data records, not separate accounts, and there are no separate access roles.

## 2. Data durability

- All data and uploaded files (documents, attachments, and the knowledge/skills
  library) must be protected by an **automatic, best-practice daily backup**.
- No single browser or device may be treated as the only durable copy.
- Backups must be **restorable**. Prefer a low-cost approach.
- The concrete backup mechanism is a `/speckit.plan` decision, not a scope/spec
  decision.

## 3. Localization

- The user-facing interface is in **Norwegian (Nynorsk)**.
- Internal code, identifiers, comments, and all **knowledge/skill content are in
  English**.

## 4. AI-readiness (design now, AI later)

- No AI features ship in the initial product, but all data and content must be
  **structured so a future AI assistant can consume it as context**.
- Knowledge/skills are stored as **on-demand folders** (a `SKILL.md` plus
  optional references), loaded only when relevant.
- Any future AI must **propose and confirm** — it never autonomously modifies
  property, scheduling, project, or historical records.

## 5. History and integrity

- History belongs to the property. Completed and skipped work remain part of the
  record and stay editable; skipped items must be visibly distinguishable from
  completed ones.
- Entities referenced by history (household members, property areas, equipment)
  are **archived, not hard-deleted**, and history preserves the value as it was
  at the time.

## 6. Calendar-anchored recurrence invariant

- Completing a recurring occurrence early or late, or skipping one occurrence,
  **never shifts the calendar anchor** of future occurrences.

## 7. Simple by default

- Creating a useful item requires only minimal information; richer optional
  fields are available but never mandatory unless the item's current state
  needs them.

## 8. Money and units

- Currency is **NOK**.
- Priority is **Low / Medium / High**.
- Durations are expressed as a **meaningful time delta** (e.g., hours, days,
  weeks).

## 9. Product boundaries

- Initial product is **one household, one house, one property**.
- The scope and specs stay **technology-agnostic**; stack, hosting, storage, and
  auth mechanisms are chosen at `/speckit.plan`.
- HOME is a **web app**, primarily used on desktop/laptop. A phone-friendly
  layout is a later enhancement, not part of the initial product.

## 10. Engineering discipline

- Favor automated tests for core behavior (scheduling, recurrence, overdue,
  completion, backup).
- Keep changes minimal and aligned with the active slice; avoid building ahead
  of the current slice.

## 11. Design and user experience

- The interface is **minimal, elegant, and modern** — calm, uncluttered layouts
  with generous whitespace, clear typography, and restrained use of color.
- Use a **small, consistent design system** (shared spacing, type scale, color
  tokens, and reusable components) so screens feel coherent.
- Deliberately **avoid a dense or dated “Windows 98” aesthetic**: no heavy
  chrome, beveled 3D widgets, or visual clutter.
- Content-first and legible; interactions feel smooth and responsive.
- Visual design stays **technology-agnostic** at the constitution level — these
  are principles, not framework or color choices (those are plan-time).
- Reinforces “simple by default”: the interface should feel effortless, not busy.
