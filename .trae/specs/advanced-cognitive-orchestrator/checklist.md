- [x] `AgentState` Pydantic model is defined with all required fields in `core/orchestrator.py`.
- [x] `Orchestrator` class is scaffolded with `_plan`, `_execute`, `_review`, and `_refine` placeholder methods.
- [x] `Orchestrator.run()` correctly implements the main cognitive `while` loop.
- [x] Terminal UI is updated to display the cognitive loop phases.

# Batch 2 Checkpoints
- [x] `_plan(state)` method is fully implemented.
- [x] `_plan` queries `session_memory` and codebase RAG for context.
- [x] LLM is prompted with query, system prompt, context, and available tools.
- [x] LLM output is structured as JSON and assigned to `state.plan`.

# Batch 4 Checkpoints
- [x] `_review(state)` method is implemented and accurately evaluates success using the LLM.
- [x] `_refine(state)` method is implemented and rewrites remaining steps upon failure.
- [x] A hard limit for refinements (e.g., max 3) is enforced per step.
- [x] The main `run` loop correctly increments `current_step_index` on success and invokes `_refine` on failure.