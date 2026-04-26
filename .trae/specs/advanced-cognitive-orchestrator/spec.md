# Advanced Cognitive Orchestrator Spec

## Why
Nexus-Prime's current agent loop is a linear "React" pattern. To handle complex, multi-step tasks efficiently and reliably, we need an advanced stateful Orchestrator that follows a formal **Plan -> Execute -> Review -> Refine** cognitive loop.

## What Changes
- Create `core/orchestrator.py` to replace `agent_loop.py` as the main nervous system.
- Define an `AgentState` Pydantic model to track query, prompt, memory, plan steps, and past actions.
- Implement the `Orchestrator` class with four main phases: `_plan()`, `_execute()`, `_review()`, and `_refine()`.
- Refactor the main entry point to visually display these cognitive phases in the terminal using Rich.
- **Note:** Implementation is divided into 4 batches. Currently executing **Batch 4: The "Review & Refine" Phase (Self-Correction)**.

## Impact
- Affected specs: Core engine execution logic, Review phase, Refine phase, Error handling.
- Affected code: `core/orchestrator.py`.

## ADDED Requirements
### Requirement: Plan Generation
The system SHALL generate a JSON-formatted plan of discrete steps based on the user's query, system prompt, memory context, and available tools.

#### Scenario: Success case
- **WHEN** orchestrator enters the plan phase
- **THEN** it queries memory and RAG, asks the LLM for a structured plan, and saves the JSON array to `state.plan`.

### Requirement: Execution Phase with Zero-Trust
The system SHALL execute the current step in the plan using the LLM to determine the correct tool and arguments, and MUST enforce Zero-Trust security.

#### Scenario: Execution case
- **WHEN** orchestrator enters the execute phase
- **THEN** it looks at `state.plan[state.current_step_index]`, routes the action to `llm_router`, passes the tool request through `security_filter.py` (Explicit Consent), and logs the output to `state.past_actions`.

### Requirement: Review and Refine Loop
The system SHALL review execution results and dynamically refine its plan if a step fails or requires adjustment, preventing infinite failing loops.

#### Scenario: Review Success
- **WHEN** orchestrator enters the review phase
- **THEN** it prompts the LLM to verify if the step was successfully accomplished. If true, it increments the step index.

#### Scenario: Refine Failure
- **WHEN** review fails or tool execution encounters an error
- **THEN** orchestrator enters the refine phase, asks the LLM to analyze the failure, and updates the remaining steps in `state.plan`. It SHALL enforce a hard limit (e.g., max 3 refinements per step).

## MODIFIED Requirements
### Requirement: Agent Execution Loop
The basic `agent_loop.py` execution is replaced by the `Orchestrator.run()` method, which orchestrates the Plan-Execute-Review-Refine phases.