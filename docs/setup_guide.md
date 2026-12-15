# Windows setup guide

These are setup instructions only. The scaffold has not installed dependencies or provisioned cloud resources.

## Prerequisites (all developers)

- Windows 10/11, Git, and VS Code.
- Python 3.12. Verify the project version with `py -3.12 --version`; Python 3.14 is not the project's configured version and should not be used for this project.
- Access to the team's approved GitHub repository.
- Project dependencies have already been installed and verified successfully on Developer 1's laptop using Python 3.12.9.

## Clone and prepare a local environment

In PowerShell, from the directory where you keep projects:

```powershell
git clone <approved-repository-url>
Set-Location .\CyberGuard_2.0
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Every teammate must independently create their own `.venv` and install the dependencies. Never commit or share `.venv` through GitHub.

If PowerShell blocks activation, use `.venv\Scripts\python.exe -m pip install -r requirements.txt` and run Python via `.venv\Scripts\python.exe`; do not change a machine-wide execution policy.

Keep `.env` local. Do not place AWS access keys or real security telemetry in it. The example configuration uses local SQLite and an optional local Ollama URL.

## Role-specific notes

- **Developer 1:** review the alert/incident contracts and dataset manifest before implementing AI modules. Keep evidence references with generated findings and record preprocessing.
- **Developer 2:** review the proposed API and database schema before implementing backend routes, persistence, or authorization. Coordinate contract changes in a pull request.
- **Developer 3:** consume the proposed response shapes; do not assume endpoints exist. AWS setup requires team approval and a least-privilege identity; no credentials belong in the repository.

## Optional Ollama

Ollama and Llama 3.2 are optional and are not Python dependencies installed by this project. Check local operating-system, hardware, and model availability before using them. Do not send sensitive logs to any model/provider without explicit team approval and a data-handling review.

## Quick checks after implementation begins

The current `app.py` is intentionally a placeholder and is not a running Flask application. Once modules and tests are added, use the repository's agreed test/build commands and the integration checklist. Do not interpret scaffold JSON examples as runtime output.
