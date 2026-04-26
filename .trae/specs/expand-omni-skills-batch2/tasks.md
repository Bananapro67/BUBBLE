# Tasks

- [x] Task 1: Implement `tools/web_search_pro.py` (Category B)
  - [x] SubTask 1.1: Define the `WebSearchProTool` class inheriting from `BaseTool`.
  - [x] SubTask 1.2: Upgrade existing basic search to fetch and parse live internet information (e.g., using DuckDuckGo search or an API like Tavily if credentials exist).
  - [x] SubTask 1.3: Ensure no explicit consent prompt is triggered for this read-only action. Load any API keys securely via `os.getenv()`.

- [x] Task 2: Implement `tools/arxiv_search.py` (Category B)
  - [x] SubTask 2.1: Define the `ArxivSearchTool` class inheriting from `BaseTool`.
  - [x] SubTask 2.2: Implement methods to query the arXiv API, fetch academic paper metadata, and synthesize raw data.
  - [x] SubTask 2.3: Ensure no explicit consent prompt is triggered for this read-only action.

- [x] Task 3: Implement `tools/session_memory.py` (Category B)
  - [x] SubTask 3.1: Define the `SessionMemoryTool` class inheriting from `BaseTool`.
  - [x] SubTask 3.2: Implement methods to perform full-text searches across `VectorMemory` (ChromaDB) and `StateMemory` (SQLite) to summarize and recall past context.
  - [x] SubTask 3.3: Ensure no explicit consent prompt is triggered for this read-only action.

- [x] Task 4: Final Integration and Validation
  - [x] SubTask 4.1: Ensure all new tools are imported correctly in `tools/__init__.py`.
  - [x] SubTask 4.2: Validate strict Type Hinting and proper schema definition for all LLM function calls across Batch 2 tools.

# Task Dependencies
- Tasks 1, 2, and 3 can be executed in parallel.
- Task 4 depends on Tasks 1, 2, and 3.