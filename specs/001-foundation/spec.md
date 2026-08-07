# Feature Specification: Foundation & Walking Skeleton

**Feature Branch**: `001-foundation`

**Created**: 2026-08-06

**Status**: Draft

**Input**: User description: "See slice-0-foundation.md (Slice 0 — Foundation & walking skeleton): a deployed, secure, backed-up single-household web app that can describe its property and organize it into areas, with a shared attachment capability that later slices reuse."

## Clarifications

### Session 2026-08-06

- Q: How should the homeowner regain access if they forget their password or get locked out of the single account? → A: A recovery code shown once during initial setup, which the homeowner stores securely (e.g., in a password manager) and uses to reset the password. No email-based reset.
- Q: How many days of daily backups should HOME keep (restore window)? → A: 30 days of daily backups.
- Q: What limits apply to attached files (max size and allowed types)? → A: Image files (JPEG, PNG, HEIC, WebP) and PDF documents, up to 25 MB per file.
- Q: How long should a sign-in last before re-authentication is required? → A: Short session — automatically sign out after about 30–60 minutes of inactivity; no persistent "stay signed in".

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Secure access to private property data (Priority: P1)

The homeowner signs in with a username and password to reach their private property data. Anyone who is not signed in is kept out of every data screen.

**Why this priority**: The app holds personal property information. Protecting it is the very first requirement, and every other capability sits behind this gate. Without it, nothing else can be trusted to ship.

**Independent Test**: Attempt to open any data screen without signing in (must be blocked), then sign in with valid credentials (granted) and with invalid credentials (denied). Delivers a trustworthy private space on its own.

**Acceptance Scenarios**:

1. **Given** no active session, **When** an unauthenticated visitor requests any property data screen, **Then** access is denied and they are directed to sign in.
2. **Given** a valid account, **When** the homeowner signs in with correct credentials, **Then** they gain access to their property data.
3. **Given** a valid account, **When** an incorrect password is submitted repeatedly, **Then** further attempts are slowed or temporarily locked.
4. **Given** an active session, **When** the homeowner signs out, **Then** the session ends and re-authentication is required to return.
5. **Given** the homeowner has forgotten their password, **When** they supply their valid recovery code, **Then** they can set a new password and regain access.

---

### User Story 2 - Describe the property (Priority: P1)

The homeowner records and edits a single profile describing their house and property. Almost every field is optional, so they can start small and enrich it over time.

**Why this priority**: The property profile is the anchor that all later context builds on. It must exist early, even in a minimal form.

**Independent Test**: Create a profile with only a short description, save, reload, and confirm it persists; later add more fields and confirm updates persist.

**Acceptance Scenarios**:

1. **Given** a signed-in homeowner with no profile yet, **When** they create a property profile with minimal information, **Then** it is saved and shown when they return.
2. **Given** an existing profile, **When** they edit any field (for example construction year), **Then** the change is saved and persists across sessions.
3. **Given** an existing profile, **When** they leave optional fields blank, **Then** the profile remains valid and usable.

---

### User Story 3 - Maintain household members (Priority: P1)

The homeowner keeps a small list of household members as records (not sign-in accounts) so they can later be assigned to work and credited for completed work.

**Why this priority**: Members are referenced throughout later slices. Establishing them — and the archive-not-delete integrity rule — early keeps future history sound.

**Independent Test**: Add a member, edit their name, archive them, and confirm archived members are retained (not permanently removed).

**Acceptance Scenarios**:

1. **Given** a signed-in homeowner, **When** they add a household member, **Then** the member appears in the household list.
2. **Given** an existing member, **When** they edit the member's details, **Then** the changes persist.
3. **Given** an existing member, **When** they archive the member, **Then** the member is retained and clearly marked as archived rather than deleted.

---

### User Story 4 - Organize the property into areas (Priority: P1)

The app starts with a set of sensible seeded property areas, and the homeowner can rename, add, or archive areas to fit their home.

**Why this priority**: Areas organize everything later (work, documents, equipment). Seeded defaults make setup effortless, while customization keeps it flexible.

**Independent Test**: Verify seeded areas exist after first setup; rename one, add one, archive one, and confirm all changes persist and archived areas are retained.

**Acceptance Scenarios**:

1. **Given** a newly set-up household, **When** the homeowner opens property areas, **Then** a set of sensible default areas is present.
2. **Given** existing areas, **When** they rename or add an area, **Then** the change persists.
3. **Given** an existing area, **When** they archive it, **Then** it is retained (not permanently deleted) and marked as archived.

---

### User Story 5 - Automatic backup and recovery (Priority: P1)

All data and uploaded files are automatically backed up every day to a durable location away from the homeowner's device, and can be restored after data loss.

**Why this priority**: HOME holds long-lived, hard-to-recreate property history. Losing it is the worst outcome, so durability belongs in the first slice.

**Independent Test**: Confirm a daily backup is produced automatically; simulate data loss and restore from the latest backup, verifying all records and files return.

**Acceptance Scenarios**:

1. **Given** the app is in normal use, **When** a day passes, **Then** an automatic backup of all data and uploaded files has been produced without any user action.
2. **Given** a recent backup exists, **When** data is lost and a restore is performed, **Then** all records and files are recovered, losing at most one day of changes.
3. **Given** backups exist, **When** the homeowner's single device or browser is unavailable, **Then** the data still exists in the backup and is not solely on that device.

---

### User Story 6 - Attach files and photos (Priority: P2)

The homeowner can attach files and photos to records through one shared attachment capability that later slices reuse, and attachments are included in backups.

**Why this priority**: Photos and documents add essential context. Building one reusable mechanism now avoids duplicating it per feature. It is P2 because the core records must exist first.

**Independent Test**: Attach a photo and a document to a record, reload to confirm they are retrievable, and confirm they survive a backup-and-restore cycle.

**Acceptance Scenarios**:

1. **Given** a record that supports attachments, **When** the homeowner attaches a file or photo, **Then** it is stored and retrievable from that record.
2. **Given** an attachment exists, **When** a backup runs, **Then** the attached file is included in the backup.
3. **Given** an unsupported file type or an oversized file, **When** the homeowner tries to attach it, **Then** the system rejects it with a clear message.

---

### User Story 7 - Norwegian (Nynorsk) interface (Priority: P2)

The user-facing interface is presented in Norwegian (Nynorsk).

**Why this priority**: The product is for a Norwegian homeowner; the interface language is part of the intended experience. It is P2 because the underlying capabilities can be built and tested before final wording.

**Independent Test**: Navigate the main screens and confirm labels, buttons, and messages are presented in Nynorsk.

**Acceptance Scenarios**:

1. **Given** the app is running, **When** the homeowner views any primary screen, **Then** its labels and messages are presented in Nynorsk.

---

### Edge Cases

- **Repeated failed sign-in**: attempts are slowed or temporarily locked; the legitimate homeowner can regain access after a cooldown.
- **Session expiry mid-edit**: after about 30–60 minutes of inactivity the session ends; the homeowner is prompted to sign in again, and in-progress input is handled gracefully rather than silently lost.
- **First run with no account**: the homeowner is guided through a one-time setup that creates the single homeowner account and shows the recovery code once.
- **Forgotten password**: the homeowner resets it using the recovery code saved at setup; if both the password and the recovery code are lost, access cannot be recovered in-app by design, so the recovery code must be kept safe.
- **Restore overwrites current state**: a restore requires explicit confirmation because it replaces current data with the backup's contents.
- **Backup during active editing**: a backup captures a consistent point-in-time copy rather than a half-written state.
- **Archiving a referenced or last-remaining entity**: archiving is always allowed; the entity is retained and marked archived, never hard-deleted.
- **Interrupted, oversized, or wrong-type attachment upload**: the upload is rejected or safely discarded with a clear message and no partial record.

## Requirements *(mandatory)*

### Functional Requirements

**Access & security**

- **FR-001**: System MUST require successful authentication before any property data or uploaded files are accessible.
- **FR-002**: System MUST authenticate the homeowner using a username and password.
- **FR-003**: System MUST protect stored credentials so they cannot be read or reversed if the data store is exposed (no plaintext passwords).
- **FR-004**: System MUST protect data transmitted between the homeowner and the application from eavesdropping.
- **FR-005**: System MUST slow or temporarily limit repeated failed sign-in attempts to deter guessing.
- **FR-006**: System MUST end a session on sign-out and require re-authentication afterward.
- **FR-007**: System MUST support a single interactive homeowner account; household members are not sign-in accounts and there are no separate access levels.
- **FR-029**: System MUST automatically end a session after about 30–60 minutes of inactivity and require re-authentication; there is no persistent "stay signed in" option.
- **FR-030**: System MUST record key security and durability events (sign-in success/failure, lockout, password reset, recovery-code use, backup completed, restore performed) in an append-only log.

**Account recovery**

- **FR-026**: System MUST generate a recovery code during initial setup and display it once for the homeowner to store securely.
- **FR-027**: Homeowner MUST be able to reset their password by supplying the valid recovery code.
- **FR-028**: System MUST store the recovery code only in a protected, non-reversible form (so it can be verified but not read back), and MUST allow the homeowner to regenerate it, which invalidates the previous code.

**Property profile**

- **FR-008**: Homeowner MUST be able to create one property profile.
- **FR-009**: Homeowner MUST be able to edit the property profile.
- **FR-010**: System MUST treat descriptive property fields as optional, allowing a valid profile with minimal information.
- **FR-011**: System MUST persist the property profile across sessions and restarts.

**Household members**

- **FR-012**: Homeowner MUST be able to add, edit, and archive household members as records.
- **FR-013**: System MUST retain archived members rather than permanently deleting them, preserving them for later references.

**Property areas**

- **FR-014**: System MUST provide sensible default property areas when a household is first set up.
- **FR-015**: Homeowner MUST be able to rename, add, and archive property areas.
- **FR-016**: System MUST retain archived property areas rather than permanently deleting them.

**Attachments**

- **FR-017**: Homeowner MUST be able to attach files and photos to records through a shared attachment capability.
- **FR-018**: System MUST accept only image files (JPEG, PNG, HEIC, WebP) and PDF documents, and MUST reject files larger than 25 MB or of an unsupported type, with a clear message.
- **FR-019**: System MUST include uploaded files in backups.

**Backup & durability**

- **FR-020**: System MUST automatically back up all stored data and uploaded files at least once per day without user action.
- **FR-021**: System MUST keep backups in a durable location that does not depend on the homeowner's single device or browser.
- **FR-022**: System MUST retain at least 30 days of daily backups so the homeowner can restore from any point within the last 30 days.
- **FR-023**: System MUST support restoring all data and uploaded files from a backup.

**Interface & persistence**

- **FR-024**: System MUST present the user-facing interface in Norwegian (Nynorsk).
- **FR-025**: System MUST durably persist all created records so they survive sessions and application restarts.

### Key Entities *(include if feature involves data)*

- **Homeowner Account**: the single sign-in identity for the product; holds the credentials and is the only interactive user.
- **Household Member**: a person record (name and optional details) belonging to the household; assignable in later slices; archived rather than deleted.
- **Property Profile**: the single house-and-property description (for example address, type, construction facts, systems, renovations, notes); nearly all fields optional.
- **Property Area**: a customizable practical area of the house or property; seeded with sensible defaults; can be renamed, added, or archived.
- **Attachment**: a file or photo linked to a record through the shared attachment capability; included in backups.
- **Backup**: a durable, restorable daily copy of all data and attachments, kept away from the homeowner's single device.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of attempts to reach property data or files without signing in are blocked.
- **SC-002**: A new homeowner can complete first-run setup (create the account and start a property profile) in under 5 minutes.
- **SC-003**: Property profile, household members, and property areas persist across sessions and application restarts with zero data loss in normal use.
- **SC-004**: An automatic backup of all data and uploaded files is produced every day without user action.
- **SC-005**: After a simulated total data loss, all records and uploaded files are fully recovered from the most recent daily backup, losing at most 24 hours of changes.
- **SC-006**: 100% of primary user-facing screens are presented in Nynorsk.
- **SC-007**: Files attached to a record remain retrievable after a full backup-and-restore cycle.
- **SC-008**: Using the recovery code saved at setup resets the password and restores access in 100% of verification tests.
- **SC-009**: The homeowner can restore data and files from any daily backup within the last 30 days.

## Assumptions

- The single homeowner account is created during a one-time initial setup; there is no open public self-registration.
- "Extra security within reason" means strong credential protection, protected sessions, encrypted transport, and throttling/lockout on repeated failed sign-ins; multi-factor authentication is **not** included in this slice.
- Account recovery uses a recovery code shown once at setup and stored by the homeowner (for example in a password manager); it stays valid until regenerated, and there is no email-based reset. If both the password and the recovery code are lost, in-app recovery is not possible by design.
- Sessions are short-lived: the homeowner is signed out after about 30–60 minutes of inactivity, and there is no persistent "stay signed in" option in this slice.
- The concrete backup mechanism and storage location are decided at planning time; this slice requires that backups are automatic, daily, durable (off the user's device), restorable, low-cost, and retained for 30 days.
- Attachments are limited to image files (JPEG, PNG, HEIC, WebP) and PDF documents, up to 25 MB per file.
- Restore is primarily an owner/operator recovery action, not a frequent everyday task.
- The experience is desktop-first; a phone-optimized layout is deferred to a later stage (per the constitution's product boundaries).
- The number of household members is small; no hard maximum is enforced.

## Dependencies

- Inherits and must comply with the HOME Constitution (proportionate security, data durability, Nynorsk UI / English internals, AI-readiness, history & integrity, simple by default, product boundaries, engineering discipline, and minimal/elegant/modern design).
- This is the first slice and has no dependency on other feature slices. Later slices (maintenance, enhancement, documents, equipment, planning, knowledge & skills) depend on the foundation established here.
