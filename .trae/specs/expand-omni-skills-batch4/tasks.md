# Tasks

- [x] Task 1: Implement `tools/diagramming.py` (Category D)
  - [x] SubTask 1.1: Define the `DiagrammingTool` class inheriting from `BaseTool`.
  - [x] SubTask 1.2: Implement methods to generate and optionally save Mermaid or PlantUML diagrams.
  - [x] SubTask 1.3: Enforce the `[Y/n]` explicit consent check before saving any diagram files to disk.

- [x] Task 2: Implement `tools/youtube_ops.py` (Category D)
  - [x] SubTask 2.1: Define the `YouTubeOpsTool` class inheriting from `BaseTool`.
  - [x] SubTask 2.2: Implement methods to extract transcripts and metadata from YouTube videos.
  - [x] SubTask 2.3: Ensure no explicit consent prompt is triggered for this read-only action.

- [x] Task 3: Final Integration and Validation
  - [x] SubTask 3.1: Ensure all new tools are imported correctly in `tools/__init__.py`.
  - [x] SubTask 3.2: Validate strict Type Hinting and proper schema definition for all LLM function calls across Batch 4 tools.

# Task Dependencies
- Tasks 1 and 2 can be executed in parallel.
- Task 3 depends on Tasks 1 and 2.