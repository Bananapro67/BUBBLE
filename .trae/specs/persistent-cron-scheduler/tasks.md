# Tasks
- [x] Task 1: Set up Infrastructure
  - [x] SubTask 1.1: Install `apscheduler` and add it to `requirements.txt`.
  - [x] SubTask 1.2: Implement `core/scheduler.py` using `apscheduler` with an `SQLAlchemyJobStore` or SQLite backend.
- [x] Task 2: Build the Proactive Output Gateway
  - [x] SubTask 2.1: Implement `core/gateway.py` to route messages (Terminal/Rich, Telegram/Discord, Webhook).
- [x] Task 3: Implement Cron Management Tool
  - [x] SubTask 3.1: Create `tools/cron_manager.py` with `add_job`, `list_jobs`, and `remove_job` methods.
  - [x] SubTask 3.2: Register `manage_cron` tool in the tools registry.
- [x] Task 4: Integrate with TUI and Main Loop
  - [x] SubTask 4.1: Update `tui.py` to add a "Proactive Mode" toggle during setup and display a "Scheduled Tasks" view using `rich.table`.
  - [x] SubTask 4.2: Update `main.py` to start the scheduler as a background thread.
- [x] Task 5: Handle Security and Testing
  - [x] SubTask 5.1: Implement implicit consent logic (bypass `[Y/n]` for scheduled tasks) and audit logging (`logs/proactive_audit.log`).
  - [x] SubTask 5.2: Create a mock job to verify the end-to-end pipeline.

# Task Dependencies
- Task 2 depends on Task 1
- Task 3 depends on Task 1
- Task 4 depends on Task 1 and 3
- Task 5 depends on Task 1, 2, 3, and 4