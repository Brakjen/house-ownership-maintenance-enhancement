# HOME — Delivery Slices

This folder breaks the product vision in [`../scope.md`](../scope.md) into a
sequence of independently buildable **slices**. `scope.md` remains the single
source of truth; each file here is a derived, self-contained brief written to be
passed to Spec Kit's `/speckit.specify`.

## How to use with Spec Kit

1. **Establish principles once.** Run `/speckit.constitution` using
   [`constitution-inputs.md`](constitution-inputs.md). These cross-cutting rules
   apply to every slice, so individual slice briefs do not repeat them.
2. **For each slice, in order**, run the standard loop:
   `/speckit.specify` (paste or reference the slice file) →
   `/speckit.clarify` → `/speckit.checklist` (optional) →
   `/speckit.plan` → `/speckit.tasks` → `/speckit.analyze` →
   `/speckit.implement`.
3. Spec Kit writes its own artifacts under `specs/<feature>/`. That directory is
   separate from this `slices/` folder.

## Slice sequence and dependencies

| # | Slice | Depends on | scope.md sections |
|---|-------|-----------|-------------------|
| 0 | [Foundation & walking skeleton](slice-0-foundation.md) | — | §4, §7, §8, §11.3, §20 |
| 1 | [Maintenance core](slice-1-maintenance-core.md) | 0 | §7.2, §10.1, §11, §13, §14, §15, §17 |
| 2 | [Enhancement & backlog](slice-2-enhancement-backlog.md) | 0, 1 | §10.2, §10.3, §11, §12, §14, §17 |
| 3 | [Documents & condition](slice-3-documents-condition.md) | 0, 1, 2 | §9, §19 |
| 4 | [Equipment inventory](slice-4-equipment.md) | 0 | §16 |
| 5 | [Planning surfaces & notifications](slice-5-planning-notifications.md) | 1, 2, 3, 4 | §14.3, §17, §18, §19 |
| 6 | [Knowledge & skills library](slice-6-knowledge-skills-library.md) | 0 | §21.4 |

```mermaid
graph TD
    S0[0 Foundation] --> S1[1 Maintenance core]
    S0 --> S4[4 Equipment]
    S0 --> S6[6 Knowledge & skills]
    S1 --> S2[2 Enhancement & backlog]
    S1 --> S3[3 Documents & condition]
    S2 --> S3
    S1 --> S5[5 Planning & notifications]
    S2 --> S5
    S3 --> S5
    S4 --> S5
```

## Notes

- Each slice is a **vertical, shippable** increment (UI + logic + storage),
  not a horizontal layer.
- User stories in each brief are prioritized **P1 (must)**, **P2 (should)**,
  **P3 (could)** so the P1 set forms that slice's minimum shippable feature.
- Where a decision was clarified with the product owner, it is called out under
  **Clarified decisions** in the relevant slice.
