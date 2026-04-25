# Tasks

- [x] Task 1: Project Initialization & Setup
  - [x] SubTask 1.1: Create the directory structure (`nexus_prime/core`, `nexus_prime/tools`, `nexus_prime/api`, `tests/`).
  - [x] SubTask 1.2: Create `.gitignore`, `requirements.txt`, and `.env.example`.
  - [x] SubTask 1.3: Write a comprehensive `README.md` explaining the architecture and setup.
  - [x] SubTask 1.4: Initialize the local Git repository.

- [x] Task 2: Core Memory Module Implementation (`core/memory.py`)
  - [x] SubTask 2.1: Implement the `VectorMemory` class using ChromaDB for semantic search.
  - [x] SubTask 2.2: Implement the `StateMemory` class using SQLite to store key-value pairs of user facts.

- [x] Task 3: Tool Registry and Basic Tools (`tools/base.py` & `tools/`)
  - [x] SubTask 3.1: Create the abstract base class for tools in `tools/base.py`.
  - [x] SubTask 3.2: Implement a dynamic registry that automatically loads tools from the `tools/` directory.
  - [x] SubTask 3.3: Implement the `web_search.py` tool.
  - [x] SubTask 3.4: Implement the `system_ops.py` tool (local file read/write, bash execution).
  - [x] SubTask 3.5: Implement the `github_ops.py` tool for repository interactions.

- [x] Task 4: The Cognitive Loop (`core/agent_loop.py`)
  - [x] SubTask 4.1: Build the core reasoning engine using `litellm`.
  - [x] SubTask 4.2: Integrate tool selection, execution, and memory querying.
  - [x] SubTask 4.3: Implement the reflection and self-correction loop (retry up to 3 times on failure).

- [x] Task 5: Proactive Daemon (`core/proactive.py`)
  - [x] SubTask 5.1: Implement the background scheduler (using APScheduler or asyncio).
  - [x] SubTask 5.2: Create the "Daily Synthesis" default background task.

- [x] Task 6: Interface, Wiring, and Testing (`api/server.py`, `main.py`, `tests/`)
  - [x] SubTask 6.1: Build FastAPI endpoints in `api/server.py`.
  - [x] SubTask 6.2: Wire the asynchronous loop, daemon, and API together in `main.py`. Ensure the FastAPI server is run via `uvicorn` in a separate background process or thread to prevent blocking.
  - [x] SubTask 6.3: Provide a CLI interface in `main.py` for immediate testing.
  - [x] SubTask 6.4: Write basic unit tests using `pytest` for `memory.py` and the `tools/` functions to ensure reliability.

- [x] Task 7: Version Control Checkpoint
  - [x] SubTask 7.1: Perform `git add .`, `git commit -m "Initial commit: Nexus-Prime core architecture and autonomous loop"`, and push to the configured remote repository.

# Task Dependencies
- Task 2 depends on Task 1
- Task 3 depends on Task 1
- Task 4 depends on Task 2 and Task 3
- Task 5 depends on Task 4
- Task 6 depends on Task 4 and Task 5
- Task 7 depends on Task 6
