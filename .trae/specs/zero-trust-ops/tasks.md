# Tasks

- [x] Task 1: Security Scaffold & Credential Masking (`core/security_filter.py`)
  - [x] SubTask 1.1: Create `core/security_filter.py` and implement regex/entropy-based secret scrubbing.
  - [x] SubTask 1.2: Implement Prompt Injection Defense (abort execution if secrets are detected in output).
  - [x] SubTask 1.3: Wrap the main LLM call in `core/agent_loop.py` with the security filter.

- [x] Task 2: Explicit Consent Check (`tools/system_ops.py`)
  - [x] SubTask 2.1: Refactor `BashExecuteTool` and `FileWriteTool` to detect destructive commands or sensitive paths.
  - [x] SubTask 2.2: Implement an interactive `[Y/n]` TUI prompt using `rich`/`questionary` to pause execution.
  - [x] SubTask 2.3: Gracefully abort the tool execution if consent is denied.

- [x] Task 3: Sandbox Isolation (`core/sandbox.py`)
  - [x] SubTask 3.1: Create a `sandbox_execution` module.
  - [x] SubTask 3.2: Implement logic to prioritize using the `docker` Python SDK as the primary sandbox. Only use a restricted subprocess as a fallback if the Docker daemon is not detected.
  - [x] SubTask 3.3: Configure volume mounting to restrict access strictly to a `workspace/` directory.

- [x] Task 4: Procedural Memory & Skill Synthesis (`core/agent_loop.py`)
  - [x] SubTask 4.1: Update the cognitive loop to catch "Tool Not Found" or similar capability gaps.
  - [x] SubTask 4.2: Implement the "Procedural Learning Loop": generate a Python script for the missing capability.
  - [x] SubTask 4.3: Test the generated script using the new `sandbox_execution` method. Include a constraint to retry a maximum of 3 times on test failure, then abort gracefully to prevent infinite loops.
  - [x] SubTask 4.4: If the test passes, format the code as a valid Tool class, write it to `tools/`, and dynamically reload the tool registry.
  - [x] SubTask 4.5: Update the SQLite `StateMemory` to record the newly synthesized skill.

- [x] Task 5: Testing & Validation
  - [x] SubTask 5.1: Write unit tests for `security_filter.py` to verify credential masking and injection defense.
  - [x] SubTask 5.2: Test the explicit consent prompt in `system_ops.py` using `unittest.mock` to ensure no destructive commands (`rm`, `del`) are executed on the host filesystem.
  - [x] SubTask 5.3: Test the procedural memory loop end-to-end, including the 3-retry abort limit.

# Task Dependencies
- Task 2 depends on Task 1
- Task 3 depends on Task 1
- Task 4 depends on Task 3
- Task 5 depends on Task 1, Task 2, Task 3, and Task 4
