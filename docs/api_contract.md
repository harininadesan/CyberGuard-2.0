# Proposed REST API contract

**Status:** All routes below are proposals. None are implemented by this scaffold. Agree on any contract change across the backend, frontend, and AI/integration owners before implementation.

## Conventions

- Prefix: `/api/v1`; JSON request and response bodies use `application/json`.
- Timestamps are UTC ISO 8601 strings. IDs are opaque strings (UUIDs are recommended).
- `severity`: `low`, `medium`, `high`, `critical`, or `unknown`.
- Incident `status`: `open`, `investigating`, `resolved`, or `closed`.
- Investigation `status`: `not_started`, `queued`, `in_progress`, `completed`, or `failed`.
- Confidence is a number from 0 to 1 or `null` if unavailable. Risk score is from 0 to 100 or `null` if not computed.
- Evidence is explicit and traceable. Empty `mitre_techniques` means no supported mapping is available; it is not an error.
- Pagination defaults to `limit=20` and `offset=0`; the maximum `limit` is `100`. Invalid pagination values must return a validation error.
- Errors use `{"error":{"code":"...","message":"..."}}`. Validation errors may include field-level details within the existing `error` structure, for example `{"error":{"code":"validation_error","message":"Invalid request.","fields":{"limit":["Must be an integer between 1 and 100."]}}}`. Do not return stack traces or secrets.
- Authentication is planned; exact session/token mechanism and role permissions must be agreed before protected routes are implemented. The examples below do not imply authentication is already present.

## Proposed endpoints

| Method | Path | Purpose | Proposed success |
|---|---|---|---|
| `GET` | `/api/v1/health` | Basic service liveness; no sensitive details | `200` with `{"status":"ok"}` |
| `GET` | `/api/v1/alerts` | List alerts; proposed filters: `severity`, `investigation_status`, `since`, `until`, `limit`, `offset` | `200` with `{"items":[...],"total":0}` |
| `GET` | `/api/v1/alerts/{alert_id}` | Retrieve one alert | `200` with the alert object |
| `GET` | `/api/v1/incidents` | List incidents; proposed filters: `status`, `severity`, `assigned_to`, `limit`, `offset` | `200` with `{"items":[...],"total":0}` |
| `POST` | `/api/v1/incidents` | Create an incident from validated analyst input and related alert IDs | `201` with the incident object |
| `GET` | `/api/v1/incidents/{incident_id}` | Retrieve one incident | `200` with the incident object |
| `PATCH` | `/api/v1/incidents/{incident_id}` | Update allowed fields such as title, status, severity, or assignee | `200` with the updated incident |
| `GET` | `/api/v1/incidents/{incident_id}/history` | Retrieve ordered incident history | `200` with `{"items":[...]}` |
| `POST` | `/api/v1/incidents/{incident_id}/notes` | Append an analyst investigation note | `201` with the appended note |
| `POST` | `/api/v1/alerts/{alert_id}/investigations` | Request a proposed investigation for an alert | `202` with an investigation status/resource |

Suggested status codes: `400` invalid input, `401` unauthenticated, `403` unauthorized, `404` resource missing, `409` state conflict, `422` semantically invalid input, and `500` unexpected server failure. Exact behavior is to be implemented and tested.

## Request and response examples

### Create incident — proposed

`POST /api/v1/incidents`

```json
{
  "title": "Analyst-reviewed activity",
  "description": "Summary grounded in linked alerts; uncertainty is stated.",
  "severity": "medium",
  "assigned_to": null,
  "related_alert_ids": ["alert-opaque-id"]
}
```

Proposed `201` response: an incident object matching `incident_format.json`, with server-assigned `incident_id`, `created_at`, and `updated_at`. `investigation_notes` starts empty unless a note is explicitly supplied through the notes endpoint.

### Request investigation — proposed

`POST /api/v1/alerts/{alert_id}/investigations`

Proposed `202 Accepted` response:

```json
{
  "investigation_id": "investigation-opaque-id",
  "alert_id": "alert-opaque-id",
  "status": "queued",
  "created_at": "2025-01-15T10:30:00Z"
}
```

### Append investigation note — proposed

`POST /api/v1/incidents/{incident_id}/notes`

```json
{
  "note": "Reviewed the cited event records; no conclusion beyond the observed evidence."
}
```

Proposed `201` response:

```json
{
  "note_id": "note-opaque-id",
  "incident_id": "incident-opaque-id",
  "author_id": "user-opaque-id",
  "created_at": "2025-01-15T10:35:00Z",
  "note": "Reviewed the cited event records; no conclusion beyond the observed evidence."
}
```

Investigation notes are append-only: existing notes must not be silently overwritten or deleted.

IDs and values above illustrate shape only; they are not actual records.

## Ownership and change control

Developer 2 owns route implementation and `database_schema.md`; Developer 1 coordinates shared alert/investigation semantics; Developer 3 consumes the agreed response shapes. Update this document and relevant examples in the same pull request as any breaking contract change.
