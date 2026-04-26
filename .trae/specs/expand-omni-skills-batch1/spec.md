# Omni-Skill Expansion (Batch 1) Spec

## Why
Nexus-Prime requires a massive expansion of its capabilities to function as an elite autonomous AI systems architect. We are introducing the "Omni-Skill" master roster to integrate advanced software development, research, productivity, and media tools, starting with Batch 1 (Software Development & DevOps).

## What Changes
- Expand the TUI Onboarding Checklist (`main.py` or equivalent setup wizard) to display the entire Omni-Skill master roster (Categories A, B, C, D) as selectable options.
- Overhaul or create `tools/github_ops.py` to handle full lifecycle management of pull requests and triaging issues.
- Create `tools/code_analysis.py` for reading codebases, identifying patterns, and debugging scripts.
- Create `tools/automated_qa.py` for navigating web applications, performing exploratory testing, and outputting bug reports.
- Create `tools/terminal_control.py` for safely running shell commands and processing background tasks.
- Enforce strict Zero-Trust compliance across all Batch 1 tools (explicit `[Y/n]` consent for state-modifying actions, sandboxing for dynamic evaluations, and credential masking via environment variables).

## Impact
- Affected specs: Tool Registry, TUI Onboarding, Zero-Trust Operations.
- Affected code: `main.py`, `tools/github_ops.py`, `tools/code_analysis.py`, `tools/automated_qa.py`, `tools/terminal_control.py`, `tools/__init__.py`.

## ADDED Requirements
### Requirement: TUI Master Roster
The system SHALL present the full Omni-Skill roster in the initial setup/configuration TUI checklist, allowing users to toggle these capabilities.

#### Scenario: Success case
- **WHEN** the user runs the initial onboarding setup
- **THEN** they see all categories (A: Dev/DevOps, B: Research, C: Productivity, D: Media) and their respective tools listed as choices.

### Requirement: Category A Tools (Batch 1)
The system SHALL provide fully functional tools for GitHub operations, code analysis, automated QA, and terminal control.
- `github_ops.py` MUST invoke explicit consent before creating, modifying, or merging PRs/issues.
- `code_analysis.py` MUST evaluate untrusted dynamic code inside the `sandbox_execution` environment.
- `automated_qa.py` MUST evaluate or run tests dynamically inside the `sandbox_execution` environment.
- `terminal_control.py` MUST invoke explicit consent before executing any shell commands on the host system.

## MODIFIED Requirements
### Requirement: Zero-Trust Security Compliance
All implemented tools MUST inherit from `BaseTool` and rigorously adhere to the Zero-Trust permission model.
- External API credentials (e.g., `GITHUB_TOKEN`) MUST be read from `os.getenv()` and NOT hardcoded.
- Outputs MUST pass through `core/security_filter.py` if returned directly to the LLM context, preventing secret leaks.