# HTTP Interface Contract: Foundation & Walking Skeleton

The Slice 0 interface is a **server-rendered web app**. "Contracts" here are the
HTTP routes: their method, path, purpose, auth requirement, request inputs, and
responses. All user-facing text is Nynorsk. All state-changing requests (POST)
carry a CSRF token. Unless noted, responses are HTML pages or redirects.

**Auth rule**: every route requires an active session **except** `/setup`,
`/login`, `/reset`, and `/static/*`. Unauthenticated access to a protected route
returns a redirect to `/login` (FR-001).

**Validation rule**: invalid form input re-renders the same page (HTTP 200) with
Nynorsk error messages and previously entered values preserved.

## First-run setup & authentication

### `GET /setup`
- **Auth**: none. **Purpose**: first-run account creation.
- **Behavior**: if no account exists, show the setup form; if an account already exists, redirect to `/login`.

### `POST /setup`
- **Auth**: none (only valid when no account exists).
- **Request**: `username`, `password`.
- **Behavior**: create the single account (argon2 hash), generate a high-entropy recovery code, seed default property areas, then render the recovery code **once** with a prompt to save it. Records `login_success`-equivalent setup.
- **Response**: recovery-code confirmation page → then `/`.

### `GET /login`
- **Auth**: none. **Purpose**: sign-in form. Redirects to `/setup` if no account exists.

### `POST /login`
- **Auth**: none.
- **Request**: `username`, `password`.
- **Behavior**: verify credentials; on success create a session and redirect to `/`; on failure increment `failed_login_count`, apply throttling/lockout past the threshold, and re-render with an error. Writes `login_success` / `login_failure` / `lockout` audit events.
- **Response**: redirect to `/` (success) or 200 with error (failure/locked).

### `POST /logout`
- **Auth**: required. **Behavior**: delete the current session; redirect to `/login` (FR-006).

### `GET /reset`
- **Auth**: none. **Purpose**: password reset form (recovery code + new password).

### `POST /reset`
- **Auth**: none.
- **Request**: `username`, `recovery_code`, `new_password`.
- **Behavior**: verify the recovery code against `recovery_code_hash`; on success set the new password and (optionally) regenerate the recovery code, showing the new one once; on failure re-render with an error. Writes `password_reset` / `recovery_used` audit events (FR-027, SC-008).

### `POST /recovery-code/regenerate`
- **Auth**: required.
- **Behavior**: generate a new recovery code, replace the stored hash (invalidating the old code), and display it once (FR-028).

## Property profile

### `GET /`
- **Auth**: required. **Purpose**: home/dashboard summarizing the property and linking to profile, members, and areas.

### `GET /property`
- **Auth**: required. **Purpose**: view/edit the property profile form (all fields optional).

### `POST /property`
- **Auth**: required.
- **Request**: any subset of the profile fields (see data-model `property_profile`).
- **Behavior**: create-or-update the single profile; a profile with minimal/empty fields is valid (FR-008…FR-011).

## Household members

### `GET /members`
- **Auth**: required. **Purpose**: list active members; option to reveal archived.

### `GET /members/new` · `POST /members`
- **Auth**: required. **Request** (POST): `name` (required), optional `relation`, `notes`.
- **Behavior**: create a member (FR-012).

### `GET /members/{id}/edit` · `POST /members/{id}`
- **Auth**: required. **Behavior**: update the member's details.

### `POST /members/{id}/archive` · `POST /members/{id}/unarchive`
- **Auth**: required. **Behavior**: set/clear `archived_at`; the member is retained, never deleted (FR-013).

## Property areas

### `GET /areas`
- **Auth**: required. **Purpose**: list areas (seeded + custom); option to reveal archived.

### `POST /areas`
- **Auth**: required. **Request**: `name` (required), optional `sort_order`.
- **Behavior**: add a custom area (FR-015).

### `POST /areas/{id}`
- **Auth**: required. **Request**: `name` and/or `sort_order`.
- **Behavior**: rename/reorder an area (seeded or custom).

### `POST /areas/{id}/archive` · `POST /areas/{id}/unarchive`
- **Auth**: required. **Behavior**: set/clear `archived_at`; retained, never deleted (FR-016).

## Attachments (shared)

### `POST /{owner_type}/{owner_id}/attachments`
- **Auth**: required. **Content-Type**: `multipart/form-data`.
- **Path params**: `owner_type` ∈ {`property_profile`, `household_member`, `property_area`}, `owner_id`.
- **Request**: `file`.
- **Behavior**: validate content type ∈ {jpeg, png, heic, webp, pdf} and size ≤ 25 MB; on success stream to object storage and record an `attachment` row, then redirect back to the owner; on failure re-render with a clear Nynorsk message (FR-017, FR-018).

### `GET /attachments/{id}`
- **Auth**: required. **Behavior**: stream/download the stored file for the given attachment.

### `POST /attachments/{id}/delete`
- **Auth**: required. **Behavior**: remove the attachment record and its stored object (optional in this slice).

## Cross-cutting contracts

- **CSRF**: all POST routes require a valid CSRF token; missing/invalid → rejected.
- **Session idle timeout**: any authenticated request past `expires_at` is treated as unauthenticated → redirect to `/login` (FR-029).
- **Localization**: all rendered text and error messages are Nynorsk (FR-024).
- **Transport**: served over TLS (FR-004).
