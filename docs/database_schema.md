# Proposed database schema

**Status:** Design only. No tables or migrations are implemented. SQLite is the local starting database; use SQLAlchemy types and a configured database URL so PostgreSQL can be supported later.

## Entities and relationships

```text
users 1 ─── * incidents (assigned_to; nullable)
users 1 ─── * incident_history (actor_id; nullable for system events)
incidents * ─── * alerts (through incident_alerts)
incidents 1 ─── * incident_history
alerts 1 ─── * investigations
```

### `users`

| Column | Proposed type | Notes |
|---|---|---|
| `id` | string / UUID | Primary key |
| `email` | string | Required, unique, normalized |
| `display_name` | string | Required |
| `password_hash` | string | Required only if password auth is selected; never store plaintext passwords |
| `role` | string | Proposed role such as analyst or admin; enforce authorization in services |
| `is_active` | boolean | Account enabled/disabled |
| `created_at`, `updated_at` | UTC timestamp | Audit timestamps |

Normalize email addresses before storage and enforce a unique constraint on the normalized value.

### `alerts`

| Column | Proposed type | Notes |
|---|---|---|
| `alert_id` | string / UUID | Primary key and contract `alert_id` |
| `timestamp` | UTC timestamp | Event/detection time, distinct from persistence time |
| `source` | string | Source system or explicitly synthetic source |
| `source_ip`, `destination_ip` | string, nullable | Parsed addresses when available; not all alerts have IPs |
| `detection_type`, `attack_type` | string, nullable | Classification; preserve uncertainty in values/evidence |
| `severity` | string | Contract enum |
| `confidence` | float, nullable | 0–1 only when a defined method computes it |
| `risk_score` | integer/float, nullable | 0–100 only when a documented scoring method computes it |
| `evidence` | JSON | Evidence references and observed facts |
| `detection_methods` | JSON | Rule/model method identifiers and versions where applicable |
| `mitre_techniques` | JSON | Evidence-supported mappings only; empty list is valid |
| `investigation_status` | string | Proposed values: `not_started`, `queued`, `in_progress`, `completed`, `failed` |
| `created_at` | UTC timestamp | Persistence time |

### `incidents`

| Column | Proposed type | Notes |
|---|---|---|
| `incident_id` | string / UUID | Primary key |
| `title`, `description` | text | Analyst-managed summary; distinguish evidence from interpretation |
| `severity` | string | Contract enum |
| `status` | string | Proposed values: `open`, `investigating`, `resolved`, `closed` |
| `assigned_to` | user ID, nullable | Foreign key to `users.id` |
| `created_at`, `updated_at` | UTC timestamp | Lifecycle timestamps |

### `investigations`

| Column | Proposed type | Notes |
|---|---|---|
| `investigation_id` | string / UUID | Primary key |
| `alert_id` | string / UUID | Foreign key to `alerts.alert_id` |
| `status` | string | Proposed values: `not_started`, `queued`, `in_progress`, `completed`, `failed` |
| `result` | JSON, nullable | Investigation output, including labeled AI interpretations when applicable |
| `created_at` | UTC timestamp | Investigation creation time |
| `updated_at` | UTC timestamp | Latest investigation status or result update |

Investigation results are separate from the original alert evidence and must never overwrite it. Generated AI interpretations must remain distinguishable from detection evidence and cannot automatically change original alert findings or evidence.

### `incident_alerts`

| Column | Proposed type | Notes |
|---|---|---|
| `incident_id` | string / UUID | Foreign key to incidents |
| `alert_id` | string / UUID | Foreign key to alerts |
| `linked_at` | UTC timestamp | When the relationship was created |

Use `(incident_id, alert_id)` as a composite primary key. This supports multiple alerts per incident and an alert linked to multiple incidents, unless the product later explicitly narrows that rule.

### `incident_history`

| Column | Proposed type | Notes |
|---|---|---|
| `history_id` | string / UUID | Primary key |
| `incident_id` | string / UUID | Foreign key to incidents |
| `actor_id` | user ID, nullable | Foreign key to users; null for an attributable system action |
| `action` | string | Event such as created, status_changed, assigned, alert_linked, or note_added |
| `details` | JSON | Minimal change details; do not duplicate secrets |
| `created_at` | UTC timestamp | Append-only event time |

Investigation notes are append-only history events (or a separate note entity if querying/authorization needs require it); the API's `investigation_notes` array is a serialized view, not a mutable database column. A note event uses `action = "note_added"` and stores the note content and author reference in `details`, for example `{"note": "...", "author_id": "..."}`. Existing notes must not be silently overwritten or deleted.

## Database portability and integrity

- Prefer SQLAlchemy-supported portable column types. JSON support and constraints must be verified against both SQLite and the selected PostgreSQL version.
- Add indexes for foreign key columns, common filters (alert timestamp/severity/status; incident status/severity/assignee and timestamps), and investigation status and creation time.
- Enforce foreign keys, uniqueness, valid enum values, and required fields in both application validation and database constraints where portable.
- Store timestamps in UTC and serialize as ISO 8601 with `Z` or an explicit UTC offset.
- Use migrations before sharing schema changes. Never commit local database files or real user/event data.
