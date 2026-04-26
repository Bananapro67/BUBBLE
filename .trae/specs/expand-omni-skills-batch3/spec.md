# Omni-Skill Expansion (Batch 3) Spec

## Why
Nexus-Prime is continuing its massive expansion of capabilities, moving to Batch 3: Productivity & Communication. This batch empowers the agent with advanced capabilities for managing workflows, communicating across channels, and handling telephony systems.

## What Changes
- Create `tools/google_workspace.py` for native automation of Gmail, Google Calendar, Sheets, and Drive.
- Create `tools/email_triage.py` for managing active inbox threads and drafting replies.
- Create `tools/linear_integration.py` for managing issues, sprints, and team velocity trackers.
- Create `tools/telephony_ops.py` for diagnostic capabilities to search, buy, and interact with Twilio numbers or trigger AI calls via Bland/Vapi.
- Enforce strict Zero-Trust compliance across all Batch 3 tools (explicit `[Y/n]` consent for state-modifying actions, and credential masking via environment variables).

## Impact
- Affected specs: Tool Registry, Zero-Trust Operations.
- Affected code: `tools/google_workspace.py`, `tools/email_triage.py`, `tools/linear_integration.py`, `tools/telephony_ops.py`, `tools/__init__.py`.

## ADDED Requirements
### Requirement: Category C Tools (Batch 3)
The system SHALL provide fully functional tools for Google Workspace integration, email triaging, Linear issue management, and Telephony operations.
- `google_workspace.py` MUST invoke explicit consent before sending emails, creating events, or modifying sheets/drive.
- `email_triage.py` MUST invoke explicit consent before sending or finalizing drafted replies.
- `linear_integration.py` MUST invoke explicit consent before creating or updating issues.
- `telephony_ops.py` MUST invoke explicit consent before buying numbers or triggering outbound AI calls.

#### Scenario: Success case
- **WHEN** the agent is asked to send an email, create a Linear ticket, or trigger a Twilio call
- **THEN** it prepares the payload and explicitly pauses the cognitive loop with an interactive `[Y/n]` TUI prompt before execution.

## MODIFIED Requirements
### Requirement: Zero-Trust Security Compliance
All implemented tools MUST inherit from `BaseTool` and rigorously adhere to the Zero-Trust permission model.
- External API credentials (e.g., `GOOGLE_CREDENTIALS`, `LINEAR_API_KEY`, `TWILIO_ACCOUNT_SID`, etc.) MUST be read from `os.getenv()` and NOT hardcoded.
- Outputs MUST pass through `core/security_filter.py` if returned directly to the LLM context, preventing secret leaks.