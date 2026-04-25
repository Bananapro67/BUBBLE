import logging
from typing import Any, Callable, Dict, Optional

from apscheduler.job import Job  # type: ignore
from apscheduler.schedulers.background import BackgroundScheduler  # type: ignore

logger = logging.getLogger(__name__)


class ProactiveManager:
    """
    Manages proactive background tasks for the agent using APScheduler.
    Provides strict typing and error handling around scheduler operations.
    """

    def __init__(self) -> None:
        """Initialize the background scheduler."""
        self.scheduler: BackgroundScheduler = BackgroundScheduler()
        self.is_running: bool = False

    def start(self) -> None:
        """Start the background scheduler."""
        if not self.is_running:
            try:
                self.scheduler.start()
                self.is_running = True
                logger.info("Proactive background scheduler started successfully.")
            except Exception as e:
                logger.error(f"Failed to start proactive scheduler: {e}", exc_info=True)
                raise RuntimeError(f"Scheduler start failed: {e}") from e

    def stop(self, wait: bool = True) -> None:
        """
        Stop the background scheduler.

        Args:
            wait (bool): Whether to wait for running jobs to finish.
        """
        if self.is_running:
            try:
                self.scheduler.shutdown(wait=wait)
                self.is_running = False
                logger.info("Proactive background scheduler stopped successfully.")
            except Exception as e:
                logger.error(f"Failed to stop proactive scheduler: {e}", exc_info=True)
                raise RuntimeError(f"Scheduler stop failed: {e}") from e

    def add_daily_task(
        self,
        task_func: Callable[..., Any],
        hour: int = 0,
        minute: int = 0,
        job_id: Optional[str] = None,
        kwargs: Optional[Dict[str, Any]] = None,
    ) -> Job:
        """
        Schedule a daily background task.

        Args:
            task_func (Callable[..., Any]): The function to execute.
            hour (int): The hour to run the task (0-23).
            minute (int): The minute to run the task (0-59).
            job_id (Optional[str]): A unique identifier for the job.
            kwargs (Optional[Dict[str, Any]]): Keyword arguments for the task function.

        Returns:
            Job: The scheduled APScheduler Job instance.

        Raises:
            ValueError: If the scheduling parameters are invalid.
            RuntimeError: If scheduling the job fails.
        """
        if not (0 <= hour <= 23) or not (0 <= minute <= 59):
            raise ValueError("Hour must be 0-23 and minute must be 0-59.")

        job_kwargs = kwargs or {}
        assigned_id = job_id or f"{task_func.__name__}_daily"

        try:
            job: Job = self.scheduler.add_job(
                task_func,
                trigger="cron",
                hour=hour,
                minute=minute,
                kwargs=job_kwargs,
                id=assigned_id,
                replace_existing=True,
            )
            logger.info(
                f"Successfully scheduled daily task '{assigned_id}' at {hour:02d}:{minute:02d}."
            )
            return job
        except Exception as e:
            logger.error(f"Failed to schedule daily task '{assigned_id}': {e}", exc_info=True)
            raise RuntimeError(f"Failed to schedule task '{assigned_id}': {e}") from e


def daily_synthesis_task(*args: Any, **kwargs: Any) -> None:
    """
    Default background task: 'Daily Synthesis'.
    
    This task is designed to run automatically at a specified time to synthesize
    the day's memory events, summarize activities, and prepare context for the next day.
    """
    logger.info("Starting 'Daily Synthesis' background task...")
    try:
        # Placeholder for complex synthesis logic
        # e.g., memory summarization, knowledge graph updates, log rotation.
        
        # Simulating a successful run
        logger.info("Daily Synthesis completed successfully.")
        
    except Exception as e:
        logger.error(f"Error during 'Daily Synthesis' task execution: {e}", exc_info=True)
        # We do not re-raise the exception to prevent the scheduler thread from crashing,
        # but we ensure it is logged appropriately.


def create_default_scheduler() -> ProactiveManager:
    """
    Factory function to create a ProactiveManager and register the default tasks.

    Returns:
        ProactiveManager: The configured manager with the Daily Synthesis task scheduled.
    """
    manager = ProactiveManager()
    
    # Register the Daily Synthesis task to run at 23:59 (11:59 PM) every day
    manager.add_daily_task(
        task_func=daily_synthesis_task,
        hour=23,
        minute=59,
        job_id="daily_synthesis_default",
    )
    
    return manager
