# Patch Security Audits Spec

## Why
A security audit was performed on the Nexus Prime project, identifying 7 vulnerabilities ranging from Critical to Low severity. These include Unauthenticated RCE, Path Traversal, OS Command Injection, and Insecure Consent Bypasses. Fixing these is essential to ensure the system is secure against unauthorized access, command execution, and data exposure.

## What Changes
- Add `Depends()` based authentication to all FastAPI endpoints in `nexus_prime/api/server.py`.
- Remove `shell=True` and pass commands as lists in `subprocess` calls in `nexus_prime/tools/terminal_control.py` and `nexus_prime/core/sandbox.py`.
- Secure the `file_path` resolution in `nexus_prime/tools/code_analysis.py` to prevent path traversal attacks.
- Update `nexus_prime/core/security_filter.py` so that headless mode does not automatically bypass consent for state-changing actions; it should fail safely or rely on API-level auth.
- Prevent excessive data exposure in API errors by catching exceptions and returning generic error messages in `nexus_prime/api/server.py`.
- Disable or protect OpenAPI docs in production environments in `nexus_prime/api/server.py`.
- Refactor `nexus_prime/tools/github_ops.py` and `nexus_prime/tools/terminal_control.py` to use the central `requires_explicit_consent` wrapper instead of calling `questionary.confirm` directly.

## Impact
- Affected specs: Security, API Access, Tool Execution
- Affected code:
  - `nexus_prime/api/server.py`
  - `nexus_prime/tools/code_analysis.py`
  - `nexus_prime/core/agent_loop.py`
  - `nexus_prime/core/security_filter.py`
  - `nexus_prime/tools/terminal_control.py`
  - `nexus_prime/core/sandbox.py`
  - `nexus_prime/tools/github_ops.py`

## ADDED Requirements
### Requirement: API Authentication
The system SHALL require a valid authentication token for all API endpoints.

#### Scenario: Unauthorized Access
- **WHEN** an unauthenticated user attempts to access `/run`
- **THEN** the system returns a 401 Unauthorized error.

### Requirement: Secure File Access
The system SHALL ensure that any file accessed by the code analysis tool is within the allowed workspace directory.

#### Scenario: Path Traversal Attempt
- **WHEN** the agent tries to read `/etc/passwd` or any file outside the workspace
- **THEN** the system rejects the operation and raises a security exception.

## MODIFIED Requirements
### Requirement: Command Execution
Subprocess executions SHALL use `shell=False` and pass arguments as lists to prevent OS command injection.

### Requirement: Headless Consent
Headless mode SHALL NOT automatically bypass consent for state-changing actions. It must rely on strict API-level authorization or safely deny the action.

### Requirement: Centralized Consent
All tools requiring user consent SHALL use the central `requires_explicit_consent` mechanism to prevent EOF errors in headless environments.

## REMOVED Requirements
None.
