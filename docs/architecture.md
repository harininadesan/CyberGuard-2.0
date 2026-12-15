# CyberGuard 2.0 architecture

## Scope and status

This document describes the planned modular-monolith architecture. Components and flows are proposed, not implemented. The scaffold does not make live detections, call an LLM, store incidents, or provision AWS resources.

## Components

- **Frontend (`frontend/`)**: planned HTML templates and static CSS/JavaScript. It owns presentation and analyst interaction, calls backend REST API endpoints, and displays alerts, incidents, and investigation status. It must not infer detection facts from presentation-only data, access the database, or access AI model files.
- **Backend (`backend/`)**: planned Flask application boundary. Routes own REST API input validation; services coordinate use cases and calls to the AI engine; models represent persisted records; and database code manages SQLAlchemy connections. The backend owns authentication, authorization, database operations, and incident management, and is the integration point between AI, database, and frontend.
- **AI engine (`ai_engine/`)**: planned independently testable Python modules for data processing, ML detection, rules, correlation, risk scoring, generative-AI investigation, MITRE mapping, and model training. AI modules must not import Flask routes, frontend code, or backend database models. Detection results must cross the module boundary through the agreed alert data contract.
- **Database**: SQLite during local development. SQLAlchemy and a configurable database URL keep a later PostgreSQL option open. Proposed entities are in `database_schema.md`. Database access belongs to backend services and models.
- **AWS deployment (`deployment/aws/`)**: future deployment configuration and operational documentation for EC2, S3, IAM, and CloudWatch. No AWS resources or credentials are created by this scaffold.

## Planned request and data flow

1. A future ingestion or test-data path supplies security events to the AI engine. Backend services initiate and coordinate this use case while the backend owns API and persistence behavior.
2. Data processing normalizes inputs. ML and rule-based detectors produce candidate findings with method and evidence references.
3. Correlation combines related findings and removes duplicates; risk scoring may prioritize them. Scores must be documented and reproducible, not presented as certainty.
4. Results cross the module boundary as the shared alert format. Missing or uncertain values remain explicitly unknown; evidence references must be retained.
5. The backend validates detection output, applies authorization, persists alerts, exposes them through REST API endpoints, and lets analysts create and update incidents. Incident history records meaningful changes.
6. If requested, an investigation service may send a minimized evidence bundle to a locally available Ollama model. It must preserve original detection evidence separately from generated explanations, and label generated conclusions, assumptions, uncertainty, and recommendations.
7. MITRE ATT&CK techniques are attached only when specific evidence supports the mapping. An empty mapping is valid.
8. The dashboard reads `/api/v1/` REST API responses and supports analyst review. Generated text never automatically changes original detections, severity, risk scores, confidence, evidence, or incident state. Later, an AWS-hosted deployment may use EC2 for the application, S3 for explicitly approved object storage, IAM for access control, and CloudWatch for operational telemetry.

## Boundaries and principles

- One deployable application with internal modules; no microservices, Docker, or Kubernetes in this stage.
- **AI engine boundary:** AI modules are independently testable Python modules. They do not import or depend on Flask routes, frontend code, or backend database models. Detection results return through the agreed alert data contract.
- **Backend boundary:** The backend owns REST API validation, authentication, authorization, database operations, and incident management. Backend services coordinate calls to the AI engine. REST routes use `/api/v1/` as the version prefix.
- **Frontend boundary:** The frontend communicates only with backend REST API endpoints. It does not directly access the database or AI model files.
- **GenAI boundary:** Preserve original detection evidence separately from LLM-generated explanations. Clearly label generated conclusions, assumptions, uncertainty, and recommendations. Generated content cannot change original detection results automatically.
- **Shared data conventions:** Alerts and incidents use UUID identifiers. Timestamps use UTC ISO 8601 strings. Severity values are `LOW`, `MEDIUM`, `HIGH`, and `CRITICAL`. Risk score is an integer or numeric value from 0–100; confidence is from 0–1. Missing or unknown evidence must remain explicitly unknown rather than being inferred or converted into a positive claim.
- **Integration and contracts:** The backend is the integration point for AI, database, and frontend interactions. Shared API and JSON contracts are changed only through coordinated GitHub pull requests with all affected module owners reviewing the change.
- API and JSON contracts in this directory are the shared integration boundary. Coordinate changes through pull requests.
- Keep secrets outside source control. Use least-privilege AWS identities if cloud deployment is later approved.
- Treat user-supplied event data and model output as untrusted input; validate and escape at appropriate boundaries.
- Do not upload sensitive logs to an external provider by default. Local Ollama is optional and its availability/privacy properties must be verified by the team.
