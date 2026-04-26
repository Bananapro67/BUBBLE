# Persistent Cron Scheduler & Proactive Gateway Spec

## Why
Nexus-Prime needs a robust "internal clock" to schedule tasks, persist them across restarts, and proactively deliver outputs to configured channels (CLI, Telegram, Webhooks). This elevates the agent from a reactive assistant to a proactive background daemon.

## What Changes
- Create a dedicated scheduling controller (`core/scheduler.py`) using `APScheduler` with SQLite persistence.
- Build a proactive output gateway (`core/gateway.py`) to route completed job outputs to multiple channels.
- Implement a Cron management tool (`tools/cron_manager.py`) so the LLM can manage its own schedule.
- Update the main TUI (`main.py` / `tui.py`) with a "Scheduled Tasks" view and a Proactive Mode toggle.
- Add implicit approval for scheduled tasks (bypassing the `[Y/n]` prompt) and audit logging to `logs/proactive_audit.log`.

## Impact
- Affected specs: Core engine, TUI wizard, Tools registry, Security filter.
- Affected code: `core/scheduler.py`, `core/gateway.py`, `tools/cron_manager.py`, `main.py`, `tui.py`, `core/agent_loop.py`.

## ADDED Requirements
### Requirement: Persistent Task Scheduling
The system SHALL support scheduling, listing, and removing one-off and recurring cron jobs, persisting them in an SQLite database.

#### Scenario: Success case
- **WHEN** user requests a daily task (e.g., "Every day at 6pm, check my unread emails and ping me on Telegram")
- **THEN** the `manage_cron` tool translates this into a cron job, saves it in the SQLite store, and executes a headless agent loop at the requested time.

### Requirement: Proactive Output Routing
The system SHALL route the output of proactive background tasks to the correct channels via a gateway.

### Requirement: Implicit Consent & Auditing
The system SHALL bypass explicit `[Y/n]` consent for tasks executed by the scheduler, instead logging them to `logs/proactive_audit.log`.