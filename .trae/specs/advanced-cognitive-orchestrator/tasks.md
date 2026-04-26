# Tasks
- [x] Task 1: Create State Management Models
  - [x] SubTask 1.1: Create `core/orchestrator.py`.
  - [x] SubTask 1.2: Define a strict Pydantic model named `AgentState` containing `original_query`, `system_prompt`, `memory_context`, `plan`, `current_step_index`, and `past_actions`.
- [x] Task 2: Scaffold the Orchestrator Class
  - [x] SubTask 2.1: Define the `Orchestrator` class.
  - [x] SubTask 2.2: Add placeholder asynchronous methods for `_plan()`, `_execute()`, `_review()`, and `_refine()`.
- [x] Task 3: Implement the Main Cognitive Loop
  - [x] SubTask 3.1: Implement the `run(user_input)` method to initialize `AgentState` and trigger a `while` loop that iterates through the cognitive phases.
- [x] Task 4: Update TUI Visualization
  - [x] SubTask 4.1: Ensure TUI elements (Rich progress bars, step indicators) are updated in `main.py` so the user can visually see the Agent cycling through the phases in the terminal.

# Batch 2 Tasks
- [x] Task 5: Implement `_plan(state)` Method
  - [x] SubTask 5.1: Create the async `_plan` method in `core/orchestrator.py` that takes `AgentState`.
- [x] Task 6: Memory Integration
  - [x] SubTask 6.1: Query `session_memory` and RAG database (`ChromaDB` or `repo_chat` tool logic) to fetch relevant past interactions or codebase context.
  - [x] SubTask 6.2: Inject the retrieved context into `state.memory_context`.
- [x] Task 7: LLM Prompting & Structured Output
  - [x] SubTask 7.1: Gather `original_query`, `system_prompt`, `memory_context`, and a list of registered tools from the tool registry.
  - [x] SubTask 7.2: Use `llm_router` to request a JSON-formatted array of discrete steps from the LLM.
  - [x] SubTask 7.3: Parse the structured JSON response and assign the array to `state.plan`.

# Task Dependencies
- Task 2 depends on Task 1
- Task 3 depends on Task 2
- Task 4 depends on Task 3
- Task 6 depends on Task 5
- Task 7 depends on Task 6