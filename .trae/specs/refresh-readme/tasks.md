# Tasks
- [x] Task 1: Validate README correctness against the repo
  - [x] SubTask 1.1: Verify referenced paths and entrypoints exist (scripts, `nexus_prime/main.py`, etc.) and fix any mismatches.
  - [x] SubTask 1.2: Verify install commands match the current repo layout (Python venv flow, Node wrapper flow).
  - [x] SubTask 1.3: Use GitHub CLI to confirm default branch/repo URLs used in one-liner install snippets (and update if needed).
- [x] Task 2: Add API usage section
  - [x] SubTask 2.1: Document `/health` and `/run` endpoints with example `curl` commands.
  - [x] SubTask 2.2: Include required auth header format (`Authorization: Bearer $NEXUS_API_TOKEN`) and brief notes on configuring the token.
- [x] Task 3: Add environment variable reference
  - [x] SubTask 3.1: Add a concise table listing key environment variables used by the app (API token, environment mode, headless mode, provider keys).
  - [x] SubTask 3.2: Add safe-production guidance (e.g., don’t use default tokens, docs disabled in production).
- [x] Task 4: Add developer guide
  - [x] SubTask 4.1: Add local dev quickstart steps (venv, run entrypoint, optional API server usage if applicable).
  - [x] SubTask 4.2: Add test commands aligned with CI usage (include `PYTHONPATH=.` where needed).

# Task Dependencies
- Task 2 depends on Task 1
- Task 3 depends on Task 1
- Task 4 depends on Task 1
