# Tasks
- [x] Task 1: Update Configuration Schema: Modify the `config.yaml` to include an `llm_routing` section with `provider`, `model_name`, `base_url`, and `active_model`.
- [x] Task 2: Build the Core LLM Router (`core/llm_router.py`): Implement a centralized module for all LLM calls using `litellm`.
  - [x] SubTask 2.1: Add `litellm.completion` to the router with dynamic key loading.
  - [x] SubTask 2.2: Implement token tracking using `litellm.token_counter` to manage context window limits.
- [x] Task 3: Refactor Cognitive Loop (`core/agent_loop.py`): Replace direct `litellm` calls with the new `llm_router.py`.
- [x] Task 4: Upgrade TUI Phase 3 (`tui.py`): Rebuild the model selection interface.
  - [x] SubTask 4.1: Create a hierarchical, categorized selection menu (Tier 1 Cloud, High-Speed, Aggregators, Local).
  - [x] SubTask 4.2: Implement secure API key prompts (`questionary.password`) that mask input.
  - [x] SubTask 4.3: Implement HTTP health checks for local models (e.g., pinging `localhost:11434` for Ollama). Display rich errors if the server is down.

# Task Dependencies
- [Task 2] depends on [Task 1]
- [Task 3] depends on [Task 2]
- [Task 4] depends on [Task 1]
