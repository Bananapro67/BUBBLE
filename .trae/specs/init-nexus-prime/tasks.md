# Tasks

- [ ] Task 1: Project Initialization & Setup
  - [ ] SubTask 1.1: Create the directory structure (`nexus_prime/core`, `nexus_prime/tools`, `nexus_prime/api`).
  - [ ] SubTask 1.2: Create `.gitignore`, `requirements.txt`, and `.env.example`.
  - [ ] SubTask 1.3: Write a comprehensive `README.md` explaining the architecture and setup.
  - [ ] SubTask 1.4: Initialize the local Git repository.

- [ ] Task 2: Core Memory Module Implementation (`core/memory.py`)
  - [ ] SubTask 2.1: Implement the `VectorMemory` class using ChromaDB for semantic search.
  - [ ] SubTask 2.2: Implement the `StateMemory` class using SQLite to store key-value pairs of user facts.

- [ ] Task 3: Tool Registry and Basic Tools (`tools/base.py` & `tools/`)
  - [ ] SubTask 3.1: Create the abstract base class for tools in `tools/base.py`.
  - [ ] SubTask 3.2: Implement a dynamic registry that automatically loads tools from the `tools/` directory.
  - [ ] SubTask 3.3: Implement the `web_search.py` tool.
  - [ ] SubTask 3.4: Implement the `system_ops.py` tool (local file read/write, bash execution).

- [ ] Task 4: The Cognitive Loop (`core/agent_loop.py`)
  - [ ] SubTask 4.1: Build the core reasoning engine using `litellm`.
  - [ ] SubTask 4.2: Integrate tool selection, execution, and memory querying.
  - [ ] SubTask 4.3: Implement the reflection and self-correction loop (retry up to 3 times on failure).

- [ ] Task 5: Proactive Daemon (`core/proactive.py`)
  - [ ] SubTask 5.1: Implement the background scheduler (using APScheduler or asyncio).
  - [ ] SubTask 5.2: Create the "Daily Synthesis" default background task.

- [ ] Task 6: Interface and Wiring (`api/server.py` & `main.py`)
  - [ ] SubTask 6.1: Build FastAPI endpoints in `api/server.py`.
  - [ ] SubTask 6.2: Wire the asynchronous loop, daemon, and API together in `main.py`.
  - [ ] SubTask 6.3: Provide a CLI interface in `main.py` for immediate testing.

- [ ] Task 7: Version Control Checkpoint
  - [ ] SubTask 7.1: Perform `git add .`, `git commit -m "Initial commit: Nexus-Prime core architecture and autonomous loop"`, and push to the configured remote repository.

# Task Dependencies
- Task 2 depends on Task 1
- Task 3 depends on Task 1
- Task 4 depends on Task 2 and Task 3
- Task 5 depends on Task 4
- Task 6 depends on Task 4 and Task 5
- Task 7 depends on Task 6
