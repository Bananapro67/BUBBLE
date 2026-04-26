import logging
from typing import Any, Dict, Optional

import litellm
from apscheduler.triggers.cron import CronTrigger

from nexus_prime.tools.base import BaseTool, register_tool
from nexus_prime.core.scheduler import scheduler, execute_scheduled_task

logger = logging.getLogger(__name__)

@register_tool
class CronManagerTool(BaseTool):
    name = "cron_manager"
    description = "Manage background cron jobs for the agent. Can add, list, and remove jobs."

    def execute(
        self,
        action: str,
        job_id: Optional[str] = None,
        task: Optional[str] = None,
        cron_expression: Optional[str] = None,
        natural_language_schedule: Optional[str] = None,
        **kwargs
    ) -> Any:
        """
        Execute cron management actions.
        
        Args:
            action: 'add', 'list', or 'remove'
            job_id: ID of the job (required for 'remove', optional for 'add')
            task: The natural language objective for the agent (required for 'add')
            cron_expression: standard cron expression (e.g. '0 5 * * *')
            natural_language_schedule: e.g. 'every day at 5pm'. If cron_expression is not provided, this will be translated to a cron expression.
        """
        if action == "list":
            return self.list_jobs()
        elif action == "remove":
            if not job_id:
                return {"error": "job_id is required for action 'remove'."}
            return self.remove_job(job_id)
        elif action == "add":
            if not task:
                return {"error": "task is required for action 'add'."}
            if not cron_expression and not natural_language_schedule:
                return {"error": "Either cron_expression or natural_language_schedule is required."}
            
            expr = cron_expression
            if not expr:
                expr = self._translate_schedule(natural_language_schedule)
                if not expr:
                    return {"error": "Failed to translate natural language schedule to cron expression."}
            
            return self.add_job(task, expr, job_id)
        else:
            return {"error": f"Unknown action: {action}"}

    def _translate_schedule(self, text: str) -> str:
        """Translate natural language to a cron expression using LLM."""
        try:
            response = litellm.completion(
                model="gpt-4o",
                messages=[
                    {"role": "system", "content": "You are an expert at translating natural language into standard 5-part cron expressions. Respond ONLY with the cron expression, nothing else. Example: '0 5 * * *'."},
                    {"role": "user", "content": f"Translate this schedule into a cron expression: {text}"}
                ],
                temperature=0.0
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            logger.error(f"Error translating schedule: {e}")
            return ""

    def add_job(self, task: str, cron_expression: str, job_id: Optional[str] = None) -> Dict[str, Any]:
        try:
            trigger = CronTrigger.from_crontab(cron_expression)
            job = scheduler.add_job(
                execute_scheduled_task,
                trigger=trigger,
                args=[task],
                id=job_id,
                replace_existing=True
            )
            return {
                "status": "success",
                "message": "Job added successfully.",
                "job_id": job.id,
                "cron_expression": cron_expression,
                "task": task,
                "next_run_time": str(job.next_run_time) if job.next_run_time else None
            }
        except Exception as e:
            logger.error(f"Error adding job: {e}")
            return {"status": "error", "error": str(e)}

    def list_jobs(self) -> Dict[str, Any]:
        try:
            jobs = scheduler.get_jobs()
            job_list = []
            for job in jobs:
                job_list.append({
                    "id": job.id,
                    "task": job.args[0] if job.args else None,
                    "next_run_time": str(job.next_run_time) if job.next_run_time else None
                })
            return {"status": "success", "jobs": job_list}
        except Exception as e:
            logger.error(f"Error listing jobs: {e}")
            return {"status": "error", "error": str(e)}

    def remove_job(self, job_id: str) -> Dict[str, Any]:
        try:
            scheduler.remove_job(job_id)
            return {"status": "success", "message": f"Job {job_id} removed."}
        except Exception as e:
            logger.error(f"Error removing job {job_id}: {e}")
            return {"status": "error", "error": str(e)}
