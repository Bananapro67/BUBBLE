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

# Batch 3 Tasks
- [x] Task 8: Implement `_execute(state)` Method
  - [x] SubTask 8.1: Create the async `_execute` method in `core/orchestrator.py`.
  - [x] SubTask 8.2: Retrieve the current plan step using `state.plan[state.current_step_index]`.
- [x] Task 9: Tool Routing & Execution
  - [x] SubTask 9.1: Use `llm_router` to decide which tool to call and with what arguments based on the current step and `state.past_actions`.
- [x] Task 10: Zero-Trust Security Integration
  - [x] SubTask 10.1: Before calling the tool, route the action through `security_filter.py` and the Explicit Consent `[Y/n]` prompt for state-changing actions.
- [x] Task 11: Output Logging
  - [x] SubTask 11.1: Capture the raw output (or error traceback) from the tool execution.
  - [x] SubTask 11.2: Append the output and tool name to `state.past_actions`.

# Batch 4 Tasks
- [x] Task 12: Implement `_review(state)` Method
  - [x] SubTask 12.1: Send the tool's output and the current plan step to the LLM.
  - [x] SubTask 12.2: Ask a binary question: "Did this execution successfully accomplish the current step? (True/False)".
  - [x] SubTask 12.3: Return a boolean indicating success.
- [x] Task 13: Implement `_refine(state)` Method
  - [x] SubTask 13.1: Provide the LLM with the failure/error and current state.
  - [x] SubTask 13.2: Request the LLM to analyze the failure and rewrite the remaining steps in `state.plan` to route around the problem.
  - [x] SubTask 13.3: Parse the new plan and update `state.plan`.
- [x] Task 14: Orchestrator Loop Integration & Hard Limits
  - [x] SubTask 14.1: Track the number of refinements per step in `Orchestrator` to prevent infinite loops (e.g., max 3 refinements per step).
  - [x] SubTask 14.2: Update the `run` method to conditionally call `_refine` if `_review` is False or if `_execute` returns an error status.
  - [x] SubTask 14.3: Increment `state.current_step_index` only when `_review` is True or the refinement limit is reached.

# Task Dependencies
- Task 2 depends on Task 1
- Task 3 depends on Task 2
- Task 4 depends on Task 3
- Task 6 depends on Task 5
- Task 7 depends on Task 6
- Task 8 depends on Task 7
- Task 9 depends on Task 8
- Task 10 depends on Task 9
- Task 11 depends on Task 10
- Task 12 depends on Task 11
- Task 13 depends on Task 12
- Task 14 depends on Task 13