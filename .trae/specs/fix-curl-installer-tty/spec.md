# Fix Codespaces Curl Installer TTY Spec

## Why
When installing via the macOS/Linux one-liner (`curl ... | bash`), stdin is consumed by the piped script. Interactive prompts (the TUI wizard powered by `questionary`/`prompt_toolkit`) may then fail with “Input is not a terminal (fd=0)” and crash with `EOFError`, especially in GitHub Codespaces.

## What Changes
- Ensure the macOS/Linux installer script reliably attaches interactive prompts to a real TTY even when invoked via `curl ... | bash`.
- Make the TUI wizard resilient when no TTY is available (graceful fallback instead of stack trace).
- Keep security posture intact: do not auto-approve risky actions and do not leak secrets in logs.

## Impact
- Affected specs: Installation, TUI Onboarding, Operational Reliability
- Affected code:
  - `scripts/setup.sh`
  - `nexus_prime/tui.py`
  - `nexus_prime/main.py` (only if needed for early TTY detection / messaging)
  - `README.md` (only if we need to adjust the recommended one-liner)

## ADDED Requirements
### Requirement: Installer Uses TTY for Prompts
The installer SHALL ensure the onboarding wizard receives a valid TTY for stdin/stdout when available, even if the script is executed via a pipe.

#### Scenario: Install via `curl | bash`
- **WHEN** the user runs `curl -sL ... | bash` in Codespaces
- **THEN** the wizard can accept keyboard input and does not emit “Input is not a terminal (fd=0)” errors.

### Requirement: Non-Interactive Fallback
The onboarding wizard SHALL fail gracefully when no TTY exists (e.g., CI), providing clear next steps without a Python stack trace.

#### Scenario: No TTY Present
- **WHEN** `stdin` is not a TTY and `/dev/tty` is unavailable
- **THEN** the wizard exits with a concise message and instructions for manual setup.

## MODIFIED Requirements
### Requirement: Onboarding Reliability
The onboarding flow SHALL not crash due to `EOFError`/TTY issues and SHALL preserve safe defaults for consent/security behavior.

## REMOVED Requirements
None.

