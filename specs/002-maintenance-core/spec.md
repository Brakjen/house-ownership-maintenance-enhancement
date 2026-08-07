# Feature Specification: Maintenance Core

**Feature Branch**: `feat/slice-1`

**Created**: 2026-08-07

**Status**: Draft

**Input**: User description: "See slice-1-maintenance-core.md (Slice 1 — Maintenance core): create and track one-off and recurring maintenance, complete or skip occurrences while preserving history, and see what is upcoming or overdue. Builds on the merged Slice 0 foundation."

## Clarifications

### Session 2026-08-07

- Q: How should the system materialize occurrences of a recurring maintenance definition? → A: Eagerly pre-generate a full year of occurrences up front (so a quarterly task shows all four and a twice-a-year task shows both), and roll the window forward so about one year is always materialized ahead. Each occurrence is completed/skipped independently, and future occurrences can be edited before they occur. Projecting occurrences beyond the materialized year is optional.
- Q: Who is recorded as having done the work? → A: A household member is the responsible/organizer (required on completion), plus an optional free-text contractor/business/company field for externally performed work. No contractor records are kept in this slice.
- Q: How far ahead should occurrences be pre-generated — rolling 12 months or a calendar year? → A: Through the end of the next calendar year (calendar-aligned), so at any time the remainder of the current year plus all of the next calendar year are materialized. Not a rolling 12-month window.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Record one-off maintenance (Priority: P1)

The homeowner records a single maintenance task (for example "service the heat pump") with a title and property area, optionally giving it an expected start date and duration.

**Why this priority**: One-off maintenance is the simplest, most common way to capture work and is the foundation the rest of the slice builds on.

**Independent Test**: Create a one-off maintenance item with only a title and area, confirm it is saved and listed; add a date and duration and confirm the changes persist.

**Acceptance Scenarios**:

1. **Given** a signed-in homeowner, **When** they create a one-off maintenance item with a title and property area, **Then** it is saved and appears in the maintenance list.
2. **Given** a one-off item without a start date, **When** it is viewed, **Then** it is shown as unscheduled.
3. **Given** an existing one-off item, **When** the homeowner sets an expected start date and duration, **Then** the changes persist.
4. **Given** a planned item, **When** the homeowner marks it as started, **Then** its status becomes in progress and the change is recorded in history.

---

### User Story 2 - Define recurring maintenance (Priority: P1)

The homeowner defines maintenance that repeats on a calendar (for example annual gutter cleaning anchored to August 1), and the system produces the individual occurrences to act on.

**Why this priority**: Calendar-anchored recurring maintenance is the heart of the product; the definition and its occurrences are distinct, and future anchors must never drift.

**Independent Test**: Create an annual definition anchored to a date; confirm an occurrence exists at that date; complete it late and confirm the next occurrence remains anchored to the same calendar date the following year.

**Acceptance Scenarios**:

1. **Given** a signed-in homeowner, **When** they create a recurring definition with a calendar anchor and interval (monthly, every N months, annual, or every N years), **Then** an occurrence is generated at the next anchored date.
2. **Given** an occurrence anchored to August 1, **When** it is completed on August 20, **Then** the following occurrence is still anchored to August 1 of the next period.
3. **Given** a recurring definition, **When** one occurrence is skipped, **Then** the definition and its future occurrences remain intact.
4. **Given** a definition recurring every three months, **When** it is viewed, **Then** all its occurrences through the end of the next calendar year are materialized and shown (four per year).

---

### User Story 3 - Complete work (Priority: P1)

When work is done, the homeowner records its completion, including what it actually cost and who performed it.

**Why this priority**: Completion with actual cost and performer is the core value of tracking maintenance and feeds the property's history.

**Independent Test**: Complete an item recording a completion date, an actual cost in NOK, and a responsible household member (optionally naming a contractor); confirm the record is stored and remains editable; confirm completion cannot be saved without an actual cost or a responsible household member.

**Acceptance Scenarios**:

1. **Given** an active maintenance item or occurrence, **When** the homeowner completes it with a completion date, an actual cost in NOK, and a responsible household member (optionally naming a contractor), **Then** it is marked completed and recorded in history.
2. **Given** a completion in progress, **When** the actual cost is left blank, **Then** completion is rejected with a clear message.
3. **Given** a completion in progress, **When** an actual cost of zero is entered, **Then** completion is accepted.
4. **Given** a completed record, **When** the homeowner edits its notes or cost later, **Then** the changes are saved.

---

### User Story 4 - Skip work (Priority: P1)

The homeowner can deliberately skip a maintenance item or occurrence, and the skip is preserved in history rather than deleted.

**Why this priority**: Skipping is a real outcome that must be distinguishable from completion and must not silently disappear.

**Independent Test**: Skip an occurrence; confirm it remains in history, is clearly marked as skipped (distinct from completed), and does not cancel future occurrences.

**Acceptance Scenarios**:

1. **Given** an active item or occurrence, **When** the homeowner skips it, **Then** it is retained in history and visibly marked as skipped.
2. **Given** a skipped occurrence of a recurring definition, **When** the next period arrives, **Then** the next occurrence still exists.

---

### User Story 5 - See overdue work (Priority: P1)

The homeowner can see which maintenance is overdue so nothing important is missed.

**Why this priority**: Surfacing overdue work is the primary reason to track maintenance at all.

**Independent Test**: Create an item whose start date plus duration is in the past and which is not completed or skipped; confirm it is flagged overdue; complete it and confirm it is no longer overdue.

**Acceptance Scenarios**:

1. **Given** an item with an expected start date and duration in the past that is neither completed nor skipped, **When** the homeowner views maintenance, **Then** the item is flagged as overdue.
2. **Given** an overdue item, **When** it is completed or skipped, **Then** it is no longer shown as overdue.
3. **Given** an item with a future start date, **When** it is viewed, **Then** it is not overdue.

---

### User Story 6 - Postpone work (Priority: P2)

The homeowner can push an item's expected start date to a later date, keeping a record of the change.

**Why this priority**: Rescheduling is common; it should be a first-class action that preserves history rather than a silent edit.

**Independent Test**: Postpone an item to a later date; confirm the expected start date changes, the reschedule is recorded in history, and the item returns to an active (not overdue) status.

**Acceptance Scenarios**:

1. **Given** an active or overdue item, **When** the homeowner postpones it to a later date, **Then** the expected start date is updated and the reschedule is recorded in history.
2. **Given** a postponed item whose new date is in the future, **When** it is viewed, **Then** it is no longer overdue.

---

### User Story 7 - Upcoming list and calendar (Priority: P2)

The homeowner can see upcoming maintenance as a chronological list and on a calendar.

**Why this priority**: Planning ahead needs a forward-looking view; it depends on the items and occurrences existing first.

**Independent Test**: With several dated items and occurrences, confirm the upcoming list is ordered by date and the calendar shows items on their expected dates.

**Acceptance Scenarios**:

1. **Given** several dated maintenance items and occurrences, **When** the homeowner opens the upcoming list, **Then** they are shown ordered by expected start date.
2. **Given** the same items, **When** the homeowner opens the calendar, **Then** each appears on its expected date.
3. **Given** a recurring definition, **When** the homeowner looks beyond the materialized horizon (end of the next calendar year), **Then** further occurrences may be shown as projected "coming" events (not yet created).

---

### User Story 8 - Change a recurring frequency (Priority: P2)

The homeowner can change how often a recurring definition repeats, and future occurrences update to match.

**Why this priority**: Maintenance cadence changes over time; historical records must stay intact while future plans adapt.

**Independent Test**: Change a definition's interval; confirm not-yet-completed future occurrences reflect the new cadence while completed and skipped history is unchanged.

**Acceptance Scenarios**:

1. **Given** a recurring definition with future occurrences, **When** the homeowner changes its interval, **Then** future not-yet-completed occurrences are updated to the new cadence.
2. **Given** the same change, **When** past completed or skipped occurrences are viewed, **Then** they are unchanged.

---

### User Story 9 - Optional planning details (Priority: P3)

The homeowner can enrich any maintenance item or occurrence with optional details.

**Why this priority**: Richer planning is valuable but never required for the basic flow.

**Independent Test**: Add priority, estimated cost, instructions, an assigned member, notes, and an attachment to an item; confirm they persist and remain optional.

**Acceptance Scenarios**:

1. **Given** a maintenance item, **When** the homeowner adds optional details (priority, estimated cost, instructions, assigned member, notes, attachment), **Then** they are saved.
2. **Given** a maintenance item, **When** optional details are left blank, **Then** the item remains valid.

---

### Edge Cases

- **Completion without a responsible member**: rejected with a clear message; a responsible household member is required (a contractor name alone is not sufficient).
- **Zero actual cost**: accepted (there was no direct expense).
- **No duration set**: an item is overdue once its expected start date alone has passed.
- **Month-end / short-month anchors**: a monthly anchor on day 31 falls on the last day of shorter months (for example the 28th/29th of February).
- **Editing a completed or skipped record**: allowed; important dates remain understandable after the edit.
- **Changing frequency while an occurrence is in progress**: the in-progress occurrence keeps its date; only later occurrences are re-cadenced.
- **Removing a recurring definition**: past completed and skipped occurrences are retained as history.
- **Assigned member later archived**: historical completion records still show who performed the work.

## Requirements *(mandatory)*

### Functional Requirements

**One-off maintenance**

- **FR-001**: Homeowner MUST be able to create a one-off maintenance item with a title and a property area.
- **FR-002**: System MUST allow an optional expected start date and expected duration on a maintenance item.
- **FR-003**: System MUST treat an item with no expected start date as unscheduled.
- **FR-004**: Homeowner MUST be able to edit a maintenance item.

**Recurring maintenance**

- **FR-005**: Homeowner MUST be able to create a recurring maintenance definition with a calendar anchor and an interval of monthly, every N months, annual, or every N years, plus an expected duration.
- **FR-006**: Recurring definition MUST support optional defaults (description, instructions, priority, estimated cost, responsible person, related equipment) applied to generated occurrences.
- **FR-007**: On creation, System MUST pre-generate all of a recurring definition's occurrences through the end of the next calendar year, and MUST keep that horizon materialized by generating more as time advances (calendar-aligned, not a rolling 12 months). Each occurrence has its own expected start date, status, completion record, actual cost, notes, and attachments, and is completed or skipped independently.
- **FR-008**: Completing an occurrence early or late MUST NOT change the calendar anchor of future occurrences.
- **FR-009**: Skipping one occurrence MUST NOT cancel the definition or its future occurrences.

**Completing work**

- **FR-010**: Homeowner MUST be able to complete a maintenance item or occurrence, recording a completion date, an actual cost in NOK, a responsible household member, and optionally the contractor/business that performed the work.
- **FR-011**: System MUST require an actual cost to complete work, and MUST accept an actual cost of zero.
- **FR-012**: System MUST require a responsible household member to complete work; the contractor/business field is optional.
- **FR-013**: Completed records MUST remain editable.
- **FR-027**: Homeowner MUST be able to mark an active (planned) item or occurrence as started (in progress); the change is recorded in history.

**Skipping work**

- **FR-014**: Homeowner MUST be able to skip a maintenance item or occurrence.
- **FR-015**: System MUST retain skipped records in history and present them as visibly distinct from completed records.

**Overdue**

- **FR-016**: System MUST compute an item as overdue when its expected start date plus expected duration has passed and it is neither completed nor skipped.
- **FR-017**: When no duration is set, System MUST treat the item as overdue once its expected start date has passed.
- **FR-018**: Overdue MUST be derived, not stored as a manually chosen status.

**Postpone (P2)**

- **FR-019**: Homeowner MUST be able to postpone an item to a later expected start date, recording the reschedule in history and returning the item to an active status.

**Views (P2)**

- **FR-020**: System MUST provide an upcoming-work list of maintenance ordered by expected start date.
- **FR-021**: System MUST provide a calendar view showing maintenance on its expected dates.
- **FR-026**: Future materialized occurrences MUST be editable (reschedule, skip, or adjust details) before they occur; beyond the materialized horizon (end of the next calendar year), the upcoming list and calendar MAY show projected occurrences as not-yet-created "coming" events.

**Frequency change (P2)**

- **FR-022**: Homeowner MUST be able to change a recurring definition's interval, updating future not-yet-completed occurrences while leaving completed and skipped occurrences unchanged.

**Optional details (P3) & history**

- **FR-023**: System MUST allow optional priority (Low/Medium/High), estimated cost (NOK), instructions, a responsible household member, an optional contractor/business, notes, related equipment (as a reference), and attachments on items and occurrences.
- **FR-024**: System MUST record reschedules, completions, and skips as history that remains understandable after later edits.
- **FR-025**: System MUST let the homeowner attach files to maintenance items and occurrences using the shared attachment capability from the foundation.

### Key Entities *(include if feature involves data)*

- **Maintenance Item**: a one-off maintenance task of kind "maintenance"; has a title, a property area, a status, and optional scheduling and planning fields; may have attachments.
- **Recurring Definition**: the template for repeating maintenance; holds the calendar anchor, interval, expected duration, and optional defaults.
- **Occurrence**: a single instance generated from a recurring definition; has its own expected start date, status, completion record, actual cost, notes, and attachments; references its definition.
- **Completion Record**: the outcome of completing an item or occurrence; captures completion date, actual cost in NOK, the responsible household member, and an optional contractor/business.
- **History Entry**: a recorded reschedule, completion, or skip preserving important dates and context.
- **Household Member** (from foundation): used as responsible person / performer.
- **Property Area** (from foundation): the area a maintenance item belongs to.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: In 100% of cases, an occurrence anchored to a calendar date keeps that anchor for the next period regardless of when the current one is completed or whether it is skipped.
- **SC-002**: Completion cannot be saved without an actual cost and a responsible household member (0% of completions bypass these).
- **SC-003**: An item is flagged overdue no later than the day after its expected start date plus duration passes, and stops being overdue immediately once completed, skipped, or postponed to the future.
- **SC-004**: 100% of skipped items remain visible in history and are distinguishable from completed items.
- **SC-005**: Changing a recurring definition's interval updates all future not-yet-completed occurrences while leaving 100% of completed and skipped history unchanged.
- **SC-006**: The homeowner can create a one-off maintenance item in under 1 minute and a recurring definition in under 2 minutes.
- **SC-007**: The upcoming list and calendar show every dated maintenance item and occurrence on its expected date.
- **SC-008**: All occurrences of a recurring definition through the end of the next calendar year are materialized and visible (for example a quarterly task shows four per year, a twice-a-year task shows two per year).

## Assumptions

- **Occurrence generation**: on creation, the system pre-generates a recurring definition's occurrences through the end of the next calendar year and keeps that horizon materialized as time advances (calendar-aligned, so the remainder of the current year plus all of next year are always available); the calendar anchor never drifts and future occurrences can be edited before they occur. Unevenly spaced twice-a-year maintenance (for example spring and late summer) is modeled as two annual definitions; evenly spaced repetition uses "every N months". Projecting occurrences beyond the materialized horizon is optional.
- Only maintenance-kind work is in scope for this slice; enhancement projects, wishlist, and backlog come in Slice 2.
- "Related equipment" is stored as a reference only; the equipment inventory arrives in Slice 4. The responsible person is a Slice 0 household member; externally performed work is captured as an optional free-text contractor/business, with no contractor records in this slice.
- Currency is NOK; duration is expressed as a meaningful time delta (for example hours, days, or weeks).
- Statuses used are Unscheduled, Planned, In progress, Completed, and Skipped; overdue is derived, not stored.
- Attachments reuse the shared attachment capability delivered in Slice 0.

## Dependencies

- Builds on **Slice 0 (Foundation)**: authentication, property areas, household members, the shared attachment capability, and automatic backup — now merged into `main`.
- Inherits and must comply with the HOME Constitution, especially the calendar-anchored recurrence invariant, history/integrity (soft-archive), simple-by-default, NOK/priority/duration units, and the minimal, elegant, modern design principle.
