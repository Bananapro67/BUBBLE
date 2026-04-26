# Omni-App Integration Hub Spec

## Why
Nexus-Prime needs to support dozens of SaaS platforms seamlessly without hardcoding individual API wrappers. A Unified Tool Adapter and local credential vault will enable efficient and secure integrations with numerous third-party applications.

## What Changes
- Create a unified dynamic adapter class (`tools/unified_adapter.py`) using dynamic API framework/OpenAPI spec parsing.
- Build a local credential vault (`core/auth_vault.py`) for securely storing and managing third-party app tokens.
- Refactor Phase 5 of the TUI wizard in `main.py` to provide a searchable, categorized "App Store" experience and secure credential prompting.
- Update `core/security_filter.py` and execution loop to enforce explicit `[Y/n]` consent for external writes (POST, PUT, DELETE) and scrub raw JSON responses to prevent token leakage.

## Impact
- Affected specs: TUI onboarding, tool registry, security layer.
- Affected code: `tools/unified_adapter.py`, `core/auth_vault.py`, `main.py`, `core/security_filter.py`, `core/agent_loop.py`.

## ADDED Requirements
### Requirement: Unified Tool Adapter
The system SHALL dynamically map third-party actions to the LLM function-calling schema based on active apps configured in `config.yaml`.

#### Scenario: Success case
- **WHEN** the agent needs to call a third-party API
- **THEN** the unified adapter parses the action and returns the correctly formatted JSON schema for the LLM.

### Requirement: Local Credential Vault
The system SHALL securely store third-party OAuth tokens and API keys locally, injecting them only at the HTTP header level during API calls.

### Requirement: Explicit Consent for External Writes
The system SHALL prompt the user with a `[Y/n]` confirmation before executing any state-modifying actions (POST, PUT, DELETE) via the unified adapter.

## MODIFIED Requirements
### Requirement: TUI Skills/Tools Onboarding
The TUI Phase 5 SHALL present a categorized, searchable list of available integrations and prompt for credentials securely, saving them to the credential vault.