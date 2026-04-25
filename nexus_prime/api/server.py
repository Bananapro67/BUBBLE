from fastapi import FastAPI, HTTPException, BackgroundTasks
from pydantic import BaseModel
import logging
from typing import Optional

from nexus_prime.core.agent_loop import AgentLoop
from nexus_prime.core.memory import VectorMemory

logger = logging.getLogger(__name__)

app = FastAPI(title="Nexus Prime API", description="API for interacting with Nexus Prime Agent", version="1.0.0")

class RunTaskRequest(BaseModel):
    task: str
    model_name: str = "gpt-4o"
    max_iterations: int = 15
    max_retries: int = 3

class RunTaskResponse(BaseModel):
    status: str
    result: Optional[str] = None
    error: Optional[str] = None

# A global memory instance could be initialized here if needed
memory_instance = VectorMemory()

@app.post("/run", response_model=RunTaskResponse)
async def run_task(request: RunTaskRequest):
    """Run a task using the agent loop."""
    try:
        agent = AgentLoop(
            model_name=request.model_name,
            memory=memory_instance,
            max_iterations=request.max_iterations,
            max_retries=request.max_retries
        )
        # AgentLoop.run is synchronous, so we run it in the main thread for now,
        # or we could use run_in_threadpool from starlette.concurrency
        from starlette.concurrency import run_in_threadpool
        result = await run_in_threadpool(agent.run, request.task)
        return RunTaskResponse(status="success", result=result)
    except Exception as e:
        logger.error(f"Error running task: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
def health_check():
    """Health check endpoint."""
    return {"status": "ok"}
