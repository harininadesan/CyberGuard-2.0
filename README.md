# CyberGuard 2.0

**AI-Powered Cloud-Based Security Threat Detection, Investigation and Incident Response Platform**

CyberGuard 2.0 is a three-developer college mini-project scaffold for building a security monitoring platform. This repository currently contains structure, configuration examples, and shared contracts only; the application and detection features are not implemented.

## Objectives and planned features

- Combine machine-learning and rule-based security detections.
- Correlate and deduplicate alerts, then prioritize them with risk scoring.
- Support generative-AI-assisted investigation with evidence-grounded explanations.
- Distinguish observed evidence from assumptions and uncertainty; map MITRE ATT&CK techniques only when evidence supports a mapping.
- Track incidents and their history through a SOC dashboard.
- Prepare for deployment on AWS EC2, S3, IAM, and CloudWatch.

No detection accuracy, live security result, or AWS deployment is claimed by this scaffold.

## Technologies

- Python 3.11 or 3.12; Flask REST APIs and Flask-SQLAlchemy.
- Pandas, NumPy, scikit-learn, and Joblib.
- Ollama with Llama 3.2 as an initial, environment-dependent option.
- HTML, CSS, JavaScript, Bootstrap; Chart.js may be evaluated if needed.
- SQLite for local development, with a database URL that can later point to PostgreSQL.
- Git, GitHub, VS Code, and a Python virtual environment.
- Planned AWS services: EC2, S3, IAM, and CloudWatch.

The planned design is a modular monolith. It does not introduce microservices, containers, or orchestration.

## Architecture summary

The `ai_engine/` prepares data and produces contract-shaped detection results. The `backend/` will expose REST APIs, persistence, authentication, and incident management. The `frontend/` will present alerts and incidents using those APIs. During local development, the modules run in one Python application and use SQLite; PostgreSQL and AWS are later deployment options. See [docs/architecture.md](docs/architecture.md) and the shared formats under `docs/`.

## Team roles

1. **Developer 1 — AI and integration lead:** datasets, AI/rule detection, correlation, risk scoring, generative-AI investigation, MITRE mapping, AI tests, and final integration.
2. **Developer 2 — backend developer:** Flask REST APIs, SQLAlchemy/database, authentication/authorization, incident management, and backend tests.
3. **Developer 3 — frontend and AWS developer:** dashboard, alert/incident views, charts and filters, AWS deployment, and cloud testing.

Exclusive ownership and shared-file coordination are documented in [docs/team_responsibilities.md](docs/team_responsibilities.md).

## Windows setup

1. Install Python 3.11 or 3.12, Git, and VS Code. Verify with `py -3.11 --version` or `py -3.12 --version`.
2. Open this repository folder in VS Code and create a virtual environment in PowerShell:

   ```powershell
   py -3.12 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

   Substitute `3.11` if using Python 3.11. If script activation is blocked by the current policy, use the Python executable at `.venv\Scripts\python.exe` directly rather than changing a machine-wide policy.
3. Install the listed packages when ready to begin development:

   ```powershell
   python -m pip install -r requirements.txt
   ```

4. Copy `.env.example` to `.env` for local settings. Keep actual secrets out of Git; `.env` is ignored. Do not add AWS credentials to this project file.
5. Ollama and its model are optional and are not installed by this repository. Confirm local availability before selecting Llama 3.2.

See [docs/setup_guide.md](docs/setup_guide.md) for role-specific setup and [docs/github_workflow.md](docs/github_workflow.md) for collaboration guidance.

## Shared contracts and project status

The proposed API and database contracts are in `docs/api_contract.md` and `docs/database_schema.md`. The JSON examples in `docs/alert_format.json` and `docs/incident_format.json` are synthetic documentation examples, not real telemetry or model output. Endpoints and data models remain proposed until implemented and tested.
