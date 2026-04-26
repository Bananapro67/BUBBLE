# Tasks
- [x] Task 1: Implement Local Credential Vault
  - [x] SubTask 1.1: Create `core/auth_vault.py` with SQLite-based or encrypted file-based storage for tokens.
  - [x] SubTask 1.2: Implement methods to save, retrieve, and delete credentials securely.
- [x] Task 2: Implement Unified Tool Adapter
  - [x] SubTask 2.1: Create `tools/unified_adapter.py` integrating dynamic OpenAPI/composio-style action mapping.
  - [x] SubTask 2.2: Ensure the adapter reads active apps from `config.yaml` and injects tokens from `auth_vault` only at execution time.
- [x] Task 3: Enforce Security for External API Calls
  - [x] SubTask 3.1: Update `tools/unified_adapter.py` and `core/agent_loop.py` to trigger the `[Y/n]` Explicit Consent check for POST/PUT/DELETE requests.
  - [x] SubTask 3.2: Update `core/security_filter.py` to mask any raw JSON responses from the adapter.
- [x] Task 4: Refactor TUI App Store Wizard
  - [x] SubTask 4.1: Update `main.py` Phase 5 to display a categorized "App Store" list of integrations using `questionary` and `rich`.
  - [x] SubTask 4.2: Implement interactive secure prompting for API keys when an app is enabled, saving directly to `auth_vault.py`.

# Task Dependencies
- Task 2 depends on Task 1
- Task 3 depends on Task 2
- Task 4 depends on Task 1