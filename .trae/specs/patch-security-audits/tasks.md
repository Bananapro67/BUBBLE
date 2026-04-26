# Tasks
- [x] Task 1: Implement API Authentication and Error Handling
  - [x] SubTask 1.1: Add token-based authentication using `Depends()` to `nexus_prime/api/server.py`.
  - [x] SubTask 1.2: Update error handling in `/run` to prevent exposing internal stack traces (return generic 500 errors).
  - [x] SubTask 1.3: Disable OpenAPI docs (`docs_url=None`, etc.) when running in a production environment.
- [x] Task 2: Fix Path Traversal and Command Injection
  - [x] SubTask 2.1: Secure `file_path` resolution in `nexus_prime/tools/code_analysis.py` by verifying it is within the allowed workspace directory.
  - [x] SubTask 2.2: Change `shell=True` to `shell=False` and parse commands into lists in `nexus_prime/tools/terminal_control.py` and `nexus_prime/core/sandbox.py`.
  - [x] SubTask 2.3: Review `sandbox_execution` fallback in `nexus_prime/core/agent_loop.py` and remove or isolate the subprocess fallback.
- [x] Task 3: Fix Consent Mechanisms
  - [x] SubTask 3.1: Update `nexus_prime/core/security_filter.py` so headless mode does not automatically bypass consent.
  - [x] SubTask 3.2: Refactor `nexus_prime/tools/github_ops.py` and `nexus_prime/tools/terminal_control.py` to use `requires_explicit_consent` instead of `questionary` directly.

# Task Dependencies
- [Task 2] can be executed in parallel with [Task 1] and [Task 3].
