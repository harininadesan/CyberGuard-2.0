# Team responsibilities and file ownership

Ownership below is exclusive for day-to-day implementation. Shared contracts and cross-cutting files are maintained by the named owner; other developers should propose changes through a pull request and obtain the listed review. This prevents simultaneous incompatible implementations.

## Developer 1 — AI lead and integration lead

**Responsibilities:** dataset collection/provenance and preprocessing; ML and rule-based detection; correlation; risk scoring; generative-AI investigation; evidence-supported MITRE ATT&CK mapping; AI tests; final integration.

**Exclusive implementation ownership:**

- `ai_engine/`
- `tests/ai_tests/`
- `tests/sample_data/`
- `docs/dataset_manifest.md`
- `docs/alert_format.json`
- `docs/incident_format.json`
- `docs/architecture.md`
- `docs/integration_checklist.md`
- Root integration/setup files: `app.py`, `config.py`, `requirements.txt`, `.env.example`, `.gitignore`, and `README.md`

Changes to the shared root files `app.py`, `config.py`, `requirements.txt`, `.env.example`, `.gitignore`, and `README.md` require coordination with all affected developers before implementation.

## Developer 2 — backend developer

**Responsibilities:** Flask backend and REST APIs; SQLAlchemy/database; authentication and authorization; incident management; backend tests.

**Exclusive implementation ownership:**

- `backend/`
- `tests/backend_tests/`
- `docs/api_contract.md`
- `docs/database_schema.md`

## Developer 3 — frontend and AWS developer

**Responsibilities:** frontend dashboard; HTML, CSS, JavaScript, Bootstrap; alert/incident visualization, charts and filters; AWS deployment; cloud monitoring and testing.

**Exclusive implementation ownership:**

- `frontend/`
- `deployment/aws/`
- `scripts/`
- `tests/integration_tests/`

Developer 3 coordinates `tests/integration_tests/`. All three developers contribute to and review integration tests involving their respective modules: Developer 1 for AI engine integration, Developer 2 for backend/API/database integration, and Developer 3 for frontend/AWS integration.

## Coordination

- `docs/setup_guide.md`, `docs/github_workflow.md`, and this ownership document are maintained by Developer 1; all developers review edits that affect their workflow.
- Any developer may request a contract change, but Developer 1 coordinates alert/AI semantics, Developer 2 coordinates API/database semantics, and Developer 3 verifies frontend/deployment impact. Merge only after all affected owners agree.
- Keep PRs focused and use the workflow in `github_workflow.md`. Ownership is not a reason to block a safety or integration fix; coordinate and document reassignment first.
