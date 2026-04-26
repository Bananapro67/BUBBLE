# Advanced Cognitive Orchestrator Spec

## Why
Nexus-Prime's current agent loop is a linear "React" pattern. To handle complex, multi-step tasks efficiently and reliably, we need an advanced stateful Orchestrator that follows a formal **Plan -> Execute -> Review -> Refine** cognitive loop.

## What Changes
- Create `core/orchestrator.py` to replace `agent_loop.py` as the main nervous system.
- Define an `AgentState` Pydantic model to track query, prompt, memory, plan steps, and past actions.
- Implement the `Orchestrator` class with four main phases: `_plan()`, `_execute()`, `_review()`, and `_refine()`.
- Refactor the main entry point to visually display these cognitive phases in the terminal using Rich.
- **Note:** Implementation is divided into 4 batches. Currently executing **Batch 1** ONLY.

## Impact
- Affected specs: Core engine execution logic.
- Affected code: `core/orchestrator.py`, `main.py`.

## ADDED Requirements
### Requirement: Stateful Orchestration
The system SHALL maintain an `AgentState` object tracking the user's ultimate goal, generated plan, and execution history.

#### Scenario: Success case
- **WHEN** user provides a complex multi-step request
- **THEN** the orchestrator initializes the state, creates a plan, executes each step sequentially, reviews the outcome, and refines if necessary.

## MODIFIED Requirements
### Requirement: Agent Execution Loop
The basic `agent_loop.py` execution is replaced by the `Orchestrator.run()` method, which orchestrates the Plan-Execute-Review-Refine phases.