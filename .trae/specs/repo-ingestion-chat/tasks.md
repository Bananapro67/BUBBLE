# Tasks

- [ ] Task 1: Dependency and Core Setup
  - [ ] SubTask 1.1: Add `pathspec` to `requirements.txt`.
  - [ ] SubTask 1.2: Install the updated `requirements.txt`.

- [x] Task 2: Build the Ingestion Pipeline (`core/repo_ingestion.py`)
  - [x] SubTask 2.1: Implement smart directory traversal using `pathspec` to respect `.gitignore` and hardcoded exclusions (e.g., `node_modules`, `.git`, `__pycache__`).
  - [x] SubTask 2.2: Implement file reading and chunking optimized for code.
  - [x] SubTask 2.3: Implement hashing to avoid re-embedding unmodified files.
  - [x] SubTask 2.4: Integrate with ChromaDB to push chunks into the `nexus_code_context` collection.

- [x] Task 3: Build the UI Progress Bar (`main.py`)
  - [x] SubTask 3.1: Add a CLI flag (e.g., `--ingest .`) to trigger ingestion.
  - [x] SubTask 3.2: Implement a `rich.progress` sequence mirroring the 5 required steps: Ingesting, Calculating, Analyzing, Mapping, Identifying.

- [x] Task 4: Build the Repo-Chat Tool (`tools/repo_chat.py`)
  - [x] SubTask 4.1: Define the `RepoChatTool` class inheriting from `BaseTool`.
  - [x] SubTask 4.2: Implement the `execute` method to convert natural language queries to embeddings and fetch the top 5 results from `nexus_code_context`.
  - [x] SubTask 4.3: Register and export the tool in `tools/__init__.py`.

- [x] Task 5: Validation
  - [x] SubTask 5.1: Validate strict Type Hinting across the new modules.
  - [x] SubTask 5.2: Ensure the ingestion engine fails gracefully on binary/unreadable files without crashing.

# Task Dependencies
- Task 1 must be completed first.
- Task 2 depends on Task 1.
- Tasks 3 and 4 depend on Task 2.
- Task 5 depends on all previous tasks.