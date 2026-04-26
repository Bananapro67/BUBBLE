# TUI Onboarding Wizard & Deployment Scripts Spec

## Why
The current setup process requires manual execution of scripts, environment setup, and configuration file editing. A "one-liner" installation method and a high-fidelity Terminal User Interface (TUI) onboarding wizard will dramatically improve the user experience, matching reference agent frameworks and enabling faster, safer deployments.

## What Changes
- Add `scripts/setup.sh` for macOS/Linux `curl` installation (handles OS detection, git clone, venv, deps).
- Add `package.json` for global `npm` installation wrapper.
- Add `scripts/setup.ps1` for Windows/WSL2 PowerShell installation.
- Refactor `nexus_prime/main.py` to replace the simple CLI with a multi-phase TUI wizard using `rich` and `questionary`.
- Create the `nexus_prime/adapters/` directory for messaging channel placeholders.
- Add `config.yaml` to store routing and enabled features.

## Impact
- Affected specs: None
- Affected code: `nexus_prime/main.py`, `requirements.txt`, new files in `scripts/` and `nexus_prime/adapters/`.

## ADDED Requirements
### Requirement: One-Liner Deployment Scripts
The system SHALL provide scripts for automated installation via curl, npm, and powershell.
#### Scenario: Curl Installation
- **WHEN** a user runs `curl -sL <url> | bash`
- **THEN** the script detects the OS, installs dependencies, clones the repo, sets up a venv, and launches the TUI.

### Requirement: TUI Onboarding Wizard
The system SHALL provide a multi-phase interactive TUI for configuration on first run.
#### Scenario: First Run
- **WHEN** a user executes `main.py` without a configured environment
- **THEN** the TUI wizard guides them through OS detection, a security compact, API selection, messaging channel setup, and tool onboarding, before "hatching" the agent.
