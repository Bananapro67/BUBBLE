# Omni-Skill Expansion (Batch 4) Spec

## Why
Nexus-Prime requires the final phase of its master roster expansion, Batch 4: Creative & Media. This batch provides tools for generating architecture blueprints and extracting/analyzing video content, completing the Omni-Skill integration.

## What Changes
- Create `tools/diagramming.py` for building architecture blueprints using Mermaid or PlantUML syntax.
- Create `tools/youtube_ops.py` for extracting transcripts and analyzing video data via automation scripts or APIs.
- Enforce strict Zero-Trust compliance across all Batch 4 tools, reading credentials via `os.getenv()` and avoiding destructive side-effects.

## Impact
- Affected specs: Tool Registry, Zero-Trust Operations.
- Affected code: `tools/diagramming.py`, `tools/youtube_ops.py`, `tools/__init__.py`.

## ADDED Requirements
### Requirement: Category D Tools (Batch 4)
The system SHALL provide fully functional tools for diagramming and YouTube media extraction.
- `diagramming.py` MUST accept structured text (Mermaid/PlantUML) and optionally save it to the file system. Since it generates files, it MUST invoke explicit consent before writing to disk.
- `youtube_ops.py` MUST extract transcripts or metadata from YouTube URLs. As a read-only operation, it bypasses the explicit consent prompt.

#### Scenario: Success case
- **WHEN** the agent is asked to generate an architecture diagram
- **THEN** it generates the Mermaid syntax, prompts for `[Y/n]` consent to save the file, and writes it to the specified path upon approval.

## MODIFIED Requirements
### Requirement: Zero-Trust Security Compliance
All implemented tools MUST inherit from `BaseTool` and rigorously adhere to the Zero-Trust permission model.
- External API credentials MUST be read from `os.getenv()` and NOT hardcoded.
- Outputs MUST pass through `core/security_filter.py` if returned directly to the LLM context, preventing secret leaks.