# Tasks

- [x] Task 1: Deployment Scripts Scaffold (`scripts/`)
  - [x] SubTask 1.1: Create `scripts/setup.sh` for macOS/Linux (OS detection, Git clone, Python venv, pip install).
  - [x] SubTask 1.2: Create `package.json` and `bin/nexus-prime.js` for npm global wrapper.
  - [x] SubTask 1.3: Create `scripts/setup.ps1` optimized for WSL2/Windows.

- [x] Task 2: Project Structure Updates & Dependencies
  - [x] SubTask 2.1: Add `rich`, `questionary`, and `pyyaml` to `requirements.txt`.
  - [x] SubTask 2.2: Create `nexus_prime/adapters/__init__.py` directory to hold messaging channel placeholders.
  - [x] SubTask 2.3: Create an initial empty or template `config.yaml`.

- [x] Task 3: TUI Wizard - Phase 1 & 2 (Bootstrap, OS Detection, Security)
  - [x] SubTask 3.1: Implement splash screen and OS/dependency detection in `nexus_prime/main.py` using `rich`.
  - [x] SubTask 3.2: Implement the Security Compact warning box and binary Yes/No confirmation (abort if No).

- [x] Task 4: TUI Wizard - Phase 3 & 4 (Config, API, Channels)
  - [x] SubTask 4.1: Implement QuickStart vs Manual mode selection.
  - [x] SubTask 4.2: Implement LLM API Provider multi-select checklist and prompt for API keys, saving to `.env`.
  - [x] SubTask 4.3: Implement Messaging Channel single-select checklist, prompt for tokens, and update `config.yaml` and `adapters/` placeholders.

- [x] Task 5: TUI Wizard - Phase 5 & 6 (Skills and Hatch)
  - [x] SubTask 5.1: Implement Skills/Tools onboarding checklist dynamically from `nexus_prime/tools/`.
  - [x] SubTask 5.2: Implement the Final "Hatch" summary screen and "Hatch in TUI (recommended)" vs "Do this later (Abort)" prompt.
  - [x] SubTask 5.3: Ensure the actual agent loop starts if "Hatch in TUI" is selected.

# Task Dependencies
- Task 2 depends on Task 1
- Task 3 depends on Task 2
- Task 4 depends on Task 3
- Task 5 depends on Task 4
