# Zero-Trust System Operations & Procedural Memory Spec

## Why
Nexus-Prime currently has basic local execution capabilities but lacks a robust security model for untrusted AI-generated code. We need to implement a "Zero-Trust" architecture that enforces explicit user consent for destructive operations, isolates code execution in a sandbox, actively scrubs credentials from outputs, and supports dynamic, self-improving "Procedural Memory" to avoid relying on unvetted third-party plugins.

## What Changes
- Add `core/security_filter.py` to aggressively scrub API keys and sensitive tokens from LLM outputs and logs.
- Refactor `tools/system_ops.py` to intercept destructive host commands (e.g., `rm`, `del`) and require an explicit `[Y/n]` TUI confirmation.
- Implement a `sandbox_execution` method prioritizing the `docker` Python SDK to isolate untrusted code execution within a designated `workspace/` directory. Use a restricted subprocess only as a fallback if the Docker daemon is not detected.
- Update `core/agent_loop.py` to wrap LLM calls with the new security filter.
- Implement the "Procedural Learning Loop" in `core/agent_loop.py`: When a requested tool is missing, the agent autonomously writes a Python script, tests it in the sandbox, saves it to `tools/`, dynamically loads it, and updates `StateMemory`.
- Add a constraint to the Procedural Learning Loop: If tool synthesis fails the sandbox test, the agent reflects and retries a maximum of 3 times before gracefully aborting.

## Impact
- Affected specs: `init-nexus-prime`
- Affected code: `core/security_filter.py` (new), `tools/system_ops.py`, `core/agent_loop.py`, `requirements.txt`.

## ADDED Requirements
### Requirement: Explicit Consent Check
The system SHALL pause and request user confirmation before executing potentially destructive host commands.
#### Scenario: Destructive Command
- **WHEN** the agent attempts to run a bash command like `rm -rf /` via `system_ops`.
- **THEN** the TUI prompts the user `[Y/n]` to confirm the execution. If denied, the execution aborts gracefully.

### Requirement: Sandbox Isolation
The system SHALL execute untrusted or newly synthesized code in an isolated environment.
#### Scenario: Evaluating Code
- **WHEN** the agent needs to test a newly generated Python script.
- **THEN** the script is executed inside a restricted Docker container or subprocess, mounting only the specific `workspace/` directory.

### Requirement: Credential Masking
The system SHALL automatically redact API keys, passwords, and tokens from all outputs.
#### Scenario: Prompt Injection Defense
- **WHEN** the agent's output contains a string resembling a secret (e.g., `OPENAI_API_KEY=sk-...`).
- **THEN** the `security_filter` replaces the secret with `[REDACTED]` and prevents it from leaking into logs or terminal output.

### Requirement: Procedural Memory (Skill Synthesis)
The system SHALL autonomously generate, test, and register missing tools, with a maximum of 3 retry attempts.
#### Scenario: Tool Synthesis Failure
- **WHEN** the agent fails to successfully test a newly synthesized tool in the sandbox after 3 reflection retries.
- **THEN** it gracefully aborts the learning loop, informs the user of the failure, and prevents an infinite coding loop.
