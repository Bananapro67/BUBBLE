# Nexus-Prime Initialization Spec

## Why
Standard AI agents wait for user input, limiting their ability to act as true autonomous assistants. "Nexus-Prime" addresses this limitation by moving beyond reactive chat into true proactive autonomy, featuring long-term memory synthesis, a background execution loop, and self-correcting execution.

## What Changes
- Initialize the Nexus-Prime repository with a clean, production-ready directory structure.
- Implement a dual-memory system utilizing ChromaDB for vector-based semantic search and SQLite for structured state data.
- Build a dynamic tool registry that automatically loads Python tools, starting with `web_search` and `system_ops`.
- Develop a core cognitive loop capable of Planning, Executing, Observing, Reflecting, and Correcting (retry on failure up to 3 times).
- Create a proactive background daemon (e.g., using APScheduler) to run tasks like "Daily Synthesis" without user prompting.
- Set up a FastAPI server for external webhooks and a CLI for immediate testing.
- Integrate `litellm` to support multiple LLM providers seamlessly.

## Impact
- Affected specs: None (New Project)
- Affected code: Complete new repository structure under the root directory (`nexus_prime/` package and `main.py`).

## ADDED Requirements
### Requirement: Proactive Background Daemon
The system SHALL run a background execution loop capable of initiating tasks independently based on schedules or events.
#### Scenario: Daily Synthesis
- **WHEN** the scheduled time or interval for Daily Synthesis is reached.
- **THEN** the agent summarizes recent logs, checks the web for relevant news based on user preferences, and stages a proactive message.

### Requirement: Hierarchical Memory
The system SHALL store short-term context, long-term semantic memories (ChromaDB), and structured state data (SQLite).
#### Scenario: Recalling User Preferences
- **WHEN** the agent needs to know a specific user fact (e.g., preferred programming language).
- **THEN** it queries the SQLite state memory or ChromaDB to retrieve and utilize the fact.

### Requirement: Self-Correction Loop
The system SHALL evaluate the results of tool executions and autonomously retry upon failure.
#### Scenario: Tool Execution Failure
- **WHEN** a tool (e.g., Python script execution via `system_ops`) throws an error.
- **THEN** the agent reads the traceback, reflects on the mistake, rewrites the code/input, and retries up to 3 times before failing.
