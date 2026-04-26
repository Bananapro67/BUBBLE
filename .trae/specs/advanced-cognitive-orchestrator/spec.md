# Advanced Cognitive Orchestrator Spec

## Why
Nexus-Prime's current agent loop is a linear "React" pattern. To handle complex, multi-step tasks efficiently and reliably, we need an advanced stateful Orchestrator that follows a formal **Plan -> Execute -> Review -> Refine** cognitive loop.

## What Changes
- Create `core/orchestrator.py` to replace `agent_loop.py` as the main nervous system.
- Define an `AgentState` Pydantic model to track query, prompt, memory, plan steps, and past actions.
- Implement the `Orchestrator` class with four main phases: `_plan()`, `_execute()`, `_review()`, and `_refine()`.
- Refactor the main entry point to visually display these cognitive phases in the terminal using Rich.
- **Note:** Implementation is divided into 4 batches. Currently executing **Batch 2: The "Plan" & "Memory" Phases**.

## Impact
- Affected specs: Core engine execution logic, Planning phase.
- Affected code: `core/orchestrator.py`.

## ADDED Requirements
### Requirement: Plan Generation
The system SHALL generate a JSON-formatted plan of discrete steps based on the user's query, system prompt, memory context, and available tools.

#### Scenario: Success case
- **WHEN** orchestrator enters the plan phase
- **THEN** it queries memory and RAG, asks the LLM for a structured plan, and saves the JSON array to `state.plan`.

## MODIFIED Requirements
### Requirement: Agent Execution Loop
The basic `agent_loop.py` execution is replaced by the `Orchestrator.run()` method, which orchestrates the Plan-Execute-Review-Refine phases.