# Module integration checklist

Use this checklist before merging a module into the shared application. Items are not marked complete by scaffolding; implementation and test evidence must be added by the responsible developer.

## Shared contracts

- [ ] Alert and incident payloads conform to `alert_format.json` and `incident_format.json`.
- [ ] UTC timestamps, severity values, nullable confidence/risk values, and IDs follow the documented contracts.
- [ ] Evidence includes traceable source references; unsupported conclusions remain labeled as assumptions or unknown.
- [ ] MITRE ATT&CK mappings are empty unless the cited evidence supports a specific technique.
- [ ] Alert `investigation_status` uses exactly `not_started`, `queued`, `in_progress`, `completed`, or `failed`; incident `status` uses exactly `open`, `investigating`, `resolved`, or `closed`.
- [ ] Contract changes are reviewed by affected owners and reflected in API/schema documentation and examples.

## AI engine — Developer 1

- [ ] Preprocessing is reproducible and dataset provenance/license is recorded.
- [ ] Input validation handles missing, malformed, and unexpected fields without silently inventing evidence.
- [ ] Rule and ML findings identify their method/reference; no unsupported accuracy or detection claims are reported.
- [ ] Correlation/deduplication behavior has focused tests, including non-matching events.
- [ ] Risk scoring has documented inputs, bounds, and tests; unavailable scores remain null.
- [ ] Generative-AI investigation distinguishes observed facts, interpretation, assumptions, and uncertainty.
- [ ] MITRE mapping tests reject unsupported mappings; no mapping is a valid result.

## Backend — Developer 2

- [ ] Request/response shapes and status codes match the proposed API contract.
- [ ] Validation, authorization, error responses, and not-found/conflict behavior have tests.
- [ ] SQLAlchemy persistence tests pass with SQLite; portability-sensitive behavior is documented.
- [ ] Incident links and append-only history are persisted consistently.
- [ ] No plaintext passwords, secrets, stack traces, or sensitive data are returned or logged.

## Frontend and AWS — Developer 3

- [ ] Dashboard consumes API responses without inventing fields or unsupported conclusions.
- [ ] Empty, loading, error, and unknown-score states are handled.
- [ ] User-controlled content is safely rendered; filters and charts use validated data.
- [ ] Cloud configuration follows least privilege and keeps credentials outside Git.
- [ ] Deployment/monitoring steps are documented and tested in an approved AWS environment before use.
- [ ] AWS resource creation is approved before provisioning; college-provided AWS credits and expected costs are checked; least-privilege permissions are used.

## Integration and release

- [ ] Focused tests for each changed module pass; relevant integration tests pass.
- [ ] All three developers use Python 3.12 on Windows, and local setup instructions work with that project Python version.
- [ ] Diff contains only intended changes and no local databases, secrets, temporary datasets, or model artifacts.
- [ ] PR review includes every affected owner; known limitations and manual steps are recorded.
