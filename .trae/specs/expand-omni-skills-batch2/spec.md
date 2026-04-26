# Omni-Skill Expansion (Batch 2) Spec

## Why
Nexus-Prime is continuing its massive expansion of capabilities, moving to Batch 2: Research & Knowledge Management. This batch empowers the agent with advanced capabilities for gathering and synthesizing information from the internet, academic sources, and its own historical memory.

## What Changes
- Create/upgrade `tools/web_search_pro.py` to fetch and parse live information from the internet, upgrading the existing basic search.
- Create `tools/arxiv_search.py` to source academic papers and synthesize raw data from arXiv.
- Create `tools/session_memory.py` to perform full-text searches across its own ChromaDB and SQLite databases of past conversations to summarize and recall context.
- Enforce strict Zero-Trust compliance across all Batch 2 tools (credential masking via environment variables). As these tools are read-only (retrieval and search), they can safely bypass the interactive `[Y/n]` consent prompt.

## Impact
- Affected specs: Tool Registry, Zero-Trust Operations.
- Affected code: `tools/web_search_pro.py`, `tools/arxiv_search.py`, `tools/session_memory.py`, `tools/__init__.py`.

## ADDED Requirements
### Requirement: Category B Tools (Batch 2)
The system SHALL provide fully functional tools for advanced web search, academic paper retrieval, and internal memory querying.
- `web_search_pro.py` MUST provide robust web search capabilities (e.g., using Tavily, DuckDuckGo, or SERP APIs) to parse live internet data.
- `arxiv_search.py` MUST query the arXiv API to fetch metadata and summaries of academic papers.
- `session_memory.py` MUST interface with `VectorMemory` (ChromaDB) and `StateMemory` (SQLite) to query historical interactions and state data.

#### Scenario: Success case
- **WHEN** the agent needs to recall a previous conversation or state
- **THEN** it uses `session_memory.py` to search the ChromaDB/SQLite storage and retrieves the relevant context without needing user intervention.

## MODIFIED Requirements
### Requirement: Zero-Trust Security Compliance
All implemented tools MUST inherit from `BaseTool` and rigorously adhere to the Zero-Trust permission model.
- External API credentials (e.g., `TAVILY_API_KEY` or similar if applicable) MUST be read from `os.getenv()` and NOT hardcoded.
- Outputs MUST pass through `core/security_filter.py` if returned directly to the LLM context, preventing secret leaks.