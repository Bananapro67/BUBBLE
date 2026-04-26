- [x] `AgentState` Pydantic model is defined with all required fields in `core/orchestrator.py`.
- [x] `Orchestrator` class is scaffolded with `_plan`, `_execute`, `_review`, and `_refine` placeholder methods.
- [x] `Orchestrator.run()` correctly implements the main cognitive `while` loop.
- [x] Terminal UI is updated to display the cognitive loop phases.

# Batch 2 Checkpoints
- [x] `_plan(state)` method is fully implemented.
- [x] `_plan` queries `session_memory` and codebase RAG for context.
- [x] LLM is prompted with query, system prompt, context, and available tools.
- [x] LLM output is structured as JSON and assigned to `state.plan`.

# Batch 3 Checkpoints
- [x] `_execute(state)` method is implemented.
- [x] `_execute` retrieves `state.plan[state.current_step_index]`.
- [x] `_execute` successfully uses `llm_router` to pick the correct tool and arguments.
- [x] The action correctly passes through `security_filter.py` with an Explicit Consent prompt for state-changing actions.
- [x] The raw output (or traceback) of the tool is captured and appended to `state.past_actions`.