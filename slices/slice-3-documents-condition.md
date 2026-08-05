# Slice 3 — Documents & condition

**Goal:** keep a property document library, record condition findings with their
sources, and turn a finding into actionable work while preserving traceability.

**Draws from** [`../scope.md`](../scope.md): §9.1 (document library), §9.2
(document metadata), §9.3 (condition information + finding conversion), §19
(history and traceability).
**Inherits** all [cross-cutting principles](constitution-inputs.md).
**Depends on:** Slice 0 (attachments/storage, areas); Slice 1 and 2 (work items,
projects, wishlist to convert findings into).

## What & why

The property's documents (condition reports, tilstandsrapporter, drawings,
purchase papers, certificates) belong to the house itself. Condition findings
extracted from them should stay linked to their source and be convertible into
work without losing that link.

## User stories

**P1**
- I can **upload property documents** with metadata (title, type, date,
  description, related areas/components, file, notes); documents are included in
  backup.
- I can **record condition findings** (building component/area, approximate age,
  observed defects, recommended action, expected remaining lifetime, assessment
  date, **source document**, **source page**, notes).
- I can **convert a finding** into a maintenance item, enhancement project,
  wishlist item, or note. The new item is **pre-filled** from the finding (title,
  description, related area, recommended action, suggested date from remaining
  lifetime) and keeps a **link back** to the finding and its source document.

**P2**
- I can browse and search the document library and open the original file.
- I can link documents to property areas and to work items.

**P3**
- I can attach photographs directly as property documents.

## Explicitly out of scope (later / decisions)

- **Automatic PDF analysis / automatic extraction** of findings — deferred
  (§23); all findings are entered manually.
- **No condition grading scale is maintained** by HOME (C7); a grade may be
  stored as free text if it appears in a report, but HOME defines no scale.
- Consolidated dashboards and notifications (Slice 5).

## Clarified decisions

- **Manual finding→work conversion is in scope**, with pre-fill and source
  linkage; automatic extraction stays deferred (C9).
- **No grading scale** owned by HOME (C7).

## Success signals

- A finding recorded from a report retains its source document and page.
- Converting a finding produces a linked, pre-filled work item/project/wishlist
  item/note.
- Documents are backed up and retrievable.
