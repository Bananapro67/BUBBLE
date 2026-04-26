# Universal LLM Support & Routing Spec

## Why
Nexus-Prime needs to support a massive roster of LLM models (OpenAI, Anthropic, Google, Groq, Local Ollama, LM Studio, OpenRouter, etc.) seamlessly. A dedicated router is required to abstract API interactions, manage API keys dynamically, and track token usage to prevent context window overflows, especially with the new RAG features. Furthermore, the TUI must allow users to easily select and configure these models, including health checks for local models.

## What Changes
- **BREAKING**: Extract `litellm.completion` calls from `core/agent_loop.py` into a new `core/llm_router.py` module.
- Add `core/llm_router.py` to handle LLM routing, dynamic key loading, and token tracking.
- Update `config.yaml` schema to include `ACTIVE_MODEL` and advanced routing details (provider, base URL).
- Refactor Phase 3 of the TUI wizard in `main.py` (or `tui.py`) to provide a categorized, hierarchical selection menu for LLM providers.
- Implement HTTP health checks for local models (e.g., Ollama/LM Studio) during the TUI setup phase.

## Impact
- Affected specs: TUI Configuration, Cognitive Loop, API Integrations
- Affected code: `nexus_prime/tui.py`, `nexus_prime/core/agent_loop.py`, `nexus_prime/core/llm_router.py`, `config.yaml`

## ADDED Requirements
### Requirement: Core LLM Router
The system SHALL route all LLM requests through `core/llm_router.py`, which uses `litellm` and tracks token usage to prevent context overflow.

#### Scenario: Success case
- **WHEN** the agent loop requests a completion
- **THEN** the router pulls the active model and API key, calls the model via `litellm`, tracks tokens, and returns the response.

### Requirement: Local Model Health Checks
The system SHALL verify the availability of local inference servers before finalizing their selection in the TUI.

#### Scenario: Local Server Down
- **WHEN** the user selects a local model (e.g., Ollama) and the server is not running
- **THEN** the TUI displays a rich error message and prompts the user to retry or select a different model.

## MODIFIED Requirements
### Requirement: TUI API Selection
The TUI wizard's Phase 3 SHALL display a categorized, hierarchical menu of LLM providers (Tier 1 Cloud, High-Speed APIs, Aggregators, Local/Privacy-First), prompt securely for keys, and save the `ACTIVE_MODEL` to `config.yaml`.
