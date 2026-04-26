# Tasks

- [x] Task 1: Update the TUI Onboarding Wizard (`main.py` or equivalent setup file)
  - [x] SubTask 1.1: Add all Omni-Skill tools (Categories A, B, C, and D) to the interactive checklist for users to select.
  - [x] SubTask 1.2: Provide clear placeholder instructions in the code or UI (e.g., `# TODO: User must set GITHUB_TOKEN in .env`) for external APIs.

- [x] Task 2: Implement `tools/github_ops.py` (Category A)
  - [x] SubTask 2.1: Define the `GithubOpsTool` class inheriting from `BaseTool`.
  - [x] SubTask 2.2: Implement methods for full lifecycle management of PRs and issues.
  - [x] SubTask 2.3: Enforce the `[Y/n]` explicit consent check for state-modifying actions (creating, updating, merging PRs/issues). Read-only actions (listing, viewing) bypass the prompt.
  - [x] SubTask 2.4: Use `os.getenv("GITHUB_TOKEN")` for API authentication.

- [x] Task 3: Implement `tools/code_analysis.py` (Category A)
  - [x] SubTask 3.1: Define the `CodeAnalysisTool` class inheriting from `BaseTool`.
  - [x] SubTask 3.2: Implement methods to read codebases, identify patterns, and debug scripts.
  - [x] SubTask 3.3: Enforce `sandbox_execution` for any dynamic code evaluation.

- [x] Task 4: Implement `tools/automated_qa.py` (Category A)
  - [x] SubTask 4.1: Define the `AutomatedQATool` class inheriting from `BaseTool`.
  - [x] SubTask 4.2: Implement methods to navigate web apps, perform exploratory testing, and output bug reports (using the `agent-browser` skill).
  - [x] SubTask 4.3: Enforce `sandbox_execution` for any dynamic test execution.

- [x] Task 5: Implement `tools/terminal_control.py` (Category A)
  - [x] SubTask 5.1: Define the `TerminalControlTool` class inheriting from `BaseTool`.
  - [x] SubTask 5.2: Implement methods for running shell commands and processing background tasks.
  - [x] SubTask 5.3: Enforce the `[Y/n]` explicit consent check for ALL shell commands executed on the host system.

- [x] Task 6: Final Integration and Validation
  - [x] SubTask 6.1: Ensure all new tools are imported correctly in `tools/__init__.py`.
  - [x] SubTask 6.2: Validate strict Type Hinting and proper schema definition for all LLM function calls.

# Task Dependencies
- Task 2, 3, 4, 5 depend on Task 1 (or can be done in parallel).
- Task 6 depends on Tasks 2, 3, 4, 5.