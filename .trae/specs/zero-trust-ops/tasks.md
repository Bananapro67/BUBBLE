# Tasks

- [ ] Task 1: Security Scaffold & Credential Masking (`core/security_filter.py`)
  - [ ] SubTask 1.1: Create `core/security_filter.py` and implement regex/entropy-based secret scrubbing.
  - [ ] SubTask 1.2: Implement Prompt Injection Defense (abort execution if secrets are detected in output).
  - [ ] SubTask 1.3: Wrap the main LLM call in `core/agent_loop.py` with the security filter.

- [ ] Task 2: Explicit Consent Check (`tools/system_ops.py`)
  - [ ] SubTask 2.1: Refactor `BashExecuteTool` and `FileWriteTool` to detect destructive commands or sensitive paths.
  - [ ] SubTask 2.2: Implement an interactive `[Y/n]` TUI prompt using `rich`/`questionary` to pause execution.
  - [ ] SubTask 2.3: Gracefully abort the tool execution if consent is denied.

- [ ] Task 3: Sandbox Isolation (`core/sandbox.py`)
  - [ ] SubTask 3.1: Create a `sandbox_execution` module.
  - [ ] SubTask 3.2: Implement logic to spin up a temporary Docker container (or highly restricted subprocess) for code execution.
  - [ ] SubTask 3.3: Configure volume mounting to restrict access strictly to a `workspace/` directory.

- [ ] Task 4: Procedural Memory & Skill Synthesis (`core/agent_loop.py`)
  - [ ] SubTask 4.1: Update the cognitive loop to catch "Tool Not Found" or similar capability gaps.
  - [ ] SubTask 4.2: Implement the "Procedural Learning Loop": generate a Python script for the missing capability.
  - [ ] SubTask 4.3: Test the generated script using the new `sandbox_execution` method.
  - [ ] SubTask 4.4: If the test passes, format the code as a valid Tool class, write it to `tools/`, and dynamically reload the tool registry.
  - [ ] SubTask 4.5: Update the SQLite `StateMemory` to record the newly synthesized skill.

- [ ] Task 5: Testing & Validation
  - [ ] SubTask 5.1: Write unit tests for `security_filter.py` to verify credential masking and injection defense.
  - [ ] SubTask 5.2: Test the explicit consent prompt in `system_ops.py`.
  - [ ] SubTask 5.3: Test the procedural memory loop end-to-end.

# Task Dependencies
- Task 2 depends on Task 1
- Task 3 depends on Task 1
- Task 4 depends on Task 3
- Task 5 depends on Task 1, Task 2, Task 3, and Task 4
