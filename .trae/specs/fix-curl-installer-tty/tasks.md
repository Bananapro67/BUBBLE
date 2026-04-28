# Tasks
- [x] Task 1: Reproduce and pinpoint the failure path
  - [x] SubTask 1.1: Identify where `questionary` is first invoked during install wizard and how stdin is configured.
  - [x] SubTask 1.2: Confirm the `curl | bash` stdin behavior and how it propagates into `python nexus_prime/main.py`.
- [x] Task 2: Fix macOS/Linux installer TTY handling (`scripts/setup.sh`)
  - [x] SubTask 2.1: Detect whether `/dev/tty` is available and, if so, redirect stdin (and optionally stdout) for the wizard to the TTY.
  - [x] SubTask 2.2: Ensure the installer still works when invoked non-interactively (no `/dev/tty`) and prints clear instructions.
- [x] Task 3: Harden wizard against non-TTY execution (`nexus_prime/tui.py`)
  - [x] SubTask 3.1: Add a single entry guard that detects non-interactive mode (`not sys.stdin.isatty()`).
  - [x] SubTask 3.2: Provide a safe fallback (manual setup instructions, do not prompt, do not crash).
- [x] Task 4: Verification
  - [x] SubTask 4.1: Add/adjust a minimal automated test (or lightweight script) ensuring non-TTY wizard path does not raise `EOFError`.
  - [x] SubTask 4.2: Document a Codespaces manual verification command sequence.
    - In Codespaces: `curl -sL https://raw.githubusercontent.com/Bananapro67/BUBBLE/main/scripts/setup.sh | bash`
    - Verify the wizard accepts keyboard input (no “Input is not a terminal (fd=0)” / no `EOFError`)
    - Non-interactive check: `curl -sL https://raw.githubusercontent.com/Bananapro67/BUBBLE/main/scripts/setup.sh | bash < /dev/null`
    - Verify a concise message is printed and the process exits without a Python traceback

# Task Dependencies
- Task 2 depends on Task 1
- Task 3 depends on Task 1
- Task 4 depends on Task 2 and Task 3
