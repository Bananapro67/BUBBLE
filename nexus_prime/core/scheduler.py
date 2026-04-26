import logging
import os
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.jobstores.sqlalchemy import SQLAlchemyJobStore

# Setup specific logger for proactive tasks
os.makedirs("logs", exist_ok=True)
proactive_logger = logging.getLogger("proactive_audit")
proactive_logger.setLevel(logging.INFO)
file_handler = logging.FileHandler("logs/proactive_audit.log")
file_handler.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
proactive_logger.addHandler(file_handler)

logger = logging.getLogger(__name__)

jobstores = {
    'default': SQLAlchemyJobStore(url='sqlite:///jobs.sqlite')
}

scheduler = BackgroundScheduler(jobstores=jobstores)

def execute_scheduled_task(task: str, model_name: str = "gpt-4o"):
    """
    Execute a headless agent loop for the given task.
    Implicit consent is handled by setting NEXUS_HEADLESS=1.
    """
    from nexus_prime.core.agent_loop import AgentLoop

    logger.info(f"Executing scheduled task: {task}")
    proactive_logger.info(f"STARTING TASK: {task}")
    
    # Set NEXUS_HEADLESS environment variable for implicit consent
    original_headless = os.environ.get("NEXUS_HEADLESS")
    os.environ["NEXUS_HEADLESS"] = "1"
    
    try:
        agent = AgentLoop(model_name=model_name)
        result = agent.run(task)
        logger.info(f"Task completed successfully: {task}")
        logger.debug(f"Task result: {result}")
        proactive_logger.info(f"COMPLETED TASK: {task} | RESULT: {result}")
        
        # Route output via gateway
        from nexus_prime.core.gateway import gateway
        gateway.route_message(
            message=f"Task: {task}\nResult: {result}",
            destination="terminal",
            title="Proactive Task Completed"
        )
        
        return result
    except Exception as e:
        logger.error(f"Error executing scheduled task '{task}': {e}")
        proactive_logger.error(f"FAILED TASK: {task} | ERROR: {e}")
        raise
    finally:
        # Restore environment variable
        if original_headless is not None:
            os.environ["NEXUS_HEADLESS"] = original_headless
        else:
            del os.environ["NEXUS_HEADLESS"]

def start_scheduler():
    if not scheduler.running:
        scheduler.start()
        logger.info("Scheduler started.")

def stop_scheduler():
    if scheduler.running:
        scheduler.shutdown()
        logger.info("Scheduler stopped.")
