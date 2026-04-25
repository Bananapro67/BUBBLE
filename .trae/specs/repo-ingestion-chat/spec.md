# Deep Codebase Ingestion & Repo-Chat Spec

## Why
Nexus-Prime needs the ability to understand its own local environment and any repository it operates within. Implementing a RAG pipeline (Repo-Chat) empowers the agent to autonomously answer queries about complex architectural layouts and file dependencies without relying purely on limited-context bash searches.

## What Changes
- Create `core/repo_ingestion.py` to traverse the target directory recursively, parse `.gitignore` rules, and extract text/code files.
- Chunk the parsed files appropriately for code, hash them to avoid duplicate processing, and insert them into a new ChromaDB collection named `nexus_code_context`.
- Update `main.py` (or the TUI) to trigger the ingestion process visually using `rich.progress` to display a professional multi-step loading sequence.
- Create `tools/repo_chat.py` inheriting from `BaseTool` to allow semantic querying of the `nexus_code_context` collection.
- Update `requirements.txt` to include `pathspec` for `.gitignore` parsing.

## Impact
- Affected specs: Core engine, Tool Registry, TUI/CLI interface.
- Affected code: `requirements.txt`, `main.py`, `core/repo_ingestion.py`, `tools/repo_chat.py`, `tools/__init__.py`.

## ADDED Requirements
### Requirement: Repository Ingestion Engine
The system SHALL provide a safe, read-only ingestion pipeline that chunks and vectorizes local codebases.

#### Scenario: Success case
- **WHEN** the user initiates a repo ingestion
- **THEN** the system parses the directory (respecting `.gitignore`), chunks the code, stores embeddings in `nexus_code_context`, and displays a `rich` multi-step progress bar.

### Requirement: Repo-Chat Tool
The system SHALL provide a new `repo_chat` tool allowing the agent to semantically query the ingested codebase.

#### Scenario: Success case
- **WHEN** the user asks "Where is the authentication middleware?"
- **THEN** the agent invokes `repo_chat`, queries ChromaDB, and returns the top 5 most relevant code snippets and paths.

## MODIFIED Requirements
### Requirement: Zero-Trust Security Compliance
- The ingestion engine MUST ONLY read files. It MUST NOT execute or dynamically evaluate the parsed code.
- File-read errors MUST be handled gracefully (skipping unreadable/binary files) without crashing the pipeline.