# README Accuracy & Enrichment Spec

## Why
The project README is the primary entry point for users and contributors. It should accurately reflect current setup, configuration, and API behavior, and provide clear developer workflows.

## What Changes
- Validate every command and file path referenced by `README.md` against the repo and update any mismatches.
- Add an **API Usage** section with authenticated request examples (matching current FastAPI auth behavior).
- Add an **Environment Variables** section describing key runtime configuration (including security-relevant settings).
- Add a **Developer Guide** section describing local development, tests, and common workflows.

## Impact
- Affected specs: Documentation, Developer Experience
- Affected code:
  - `README.md`

## ADDED Requirements
### Requirement: Documented API Usage
The README SHALL include a runnable example for calling `/health` and `/run` with the required Authorization header.

#### Scenario: Authenticated API Call
- **WHEN** a user follows the README API example and provides `NEXUS_API_TOKEN`
- **THEN** the example includes `Authorization: Bearer ...` and matches the API’s expected auth scheme.

### Requirement: Documented Configuration
The README SHALL include an environment variable reference section for the main runtime settings and provider keys.

#### Scenario: User Configures Environment
- **WHEN** a user configures Nexus Prime via environment variables
- **THEN** the README lists the required variables and explains safe defaults and production guidance.

### Requirement: Developer Workflow
The README SHALL include a developer guide with local run instructions and test commands that match the repo’s current layout.

#### Scenario: Developer Runs Tests
- **WHEN** a developer follows the README test instructions
- **THEN** the commands work in a clean checkout and use the correct invocation (e.g., `PYTHONPATH=.` where needed).

## MODIFIED Requirements
### Requirement: Setup Instructions Accuracy
All setup instructions in the README SHALL reflect existing scripts and current entrypoints.

## REMOVED Requirements
None.

