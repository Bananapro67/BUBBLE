import asyncio
import argparse
import logging
import sys
import os
import platform
import subprocess
import threading
import uvicorn

from nexus_prime.core.agent_loop import AgentLoop
from nexus_prime.core.scheduler import scheduler, start_scheduler, stop_scheduler, execute_scheduled_task
from nexus_prime.core.memory import VectorMemory
from nexus_prime.api.server import app
from nexus_prime.tui import run_tui_wizard

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def run_api_server(host: str, port: int):
    """Run the FastAPI server using Uvicorn."""
    uvicorn.run(app, host=host, port=port, log_level="warning")

async def async_cli(model_name: str = "gpt-4o", fallback_models: list = None):
    """An asynchronous command-line interface for the agent."""
    print(f"Welcome to Nexus Prime CLI! Using model: {model_name}\nType 'exit' or 'quit' to stop.")
    memory = VectorMemory()
    agent = AgentLoop(model_name=model_name, memory=memory, fallback_models=fallback_models)
    
    loop = asyncio.get_running_loop()
    
    while True:
        try:
            # Run input() in a thread to avoid blocking the asyncio event loop
            user_input = await loop.run_in_executor(None, input, "\nNexus Prime> ")
            user_input = user_input.strip()
            
            if not user_input:
                continue
            
            if user_input.lower() in ['exit', 'quit']:
                print("Exiting CLI...")
                break
                
            print("Processing...")
            # AgentLoop.run is synchronous, run it in executor
            result = await loop.run_in_executor(None, agent.run, user_input)
            print(f"\nAgent: {result}")
            
        except EOFError:
            break
        except KeyboardInterrupt:
            break
        except Exception as e:
            logger.error(f"Error in CLI: {e}")
            print(f"Error: {e}")

async def main():
    parser = argparse.ArgumentParser(description="Nexus Prime Agent System")
    parser.add_argument("--host", type=str, default="127.0.0.1", help="API server host")
    parser.add_argument("--port", type=int, default=8000, help="API server port")
    parser.add_argument("--no-api", action="store_true", help="Disable API server")
    parser.add_argument("--no-daemon", action="store_true", help="Disable background daemon")
    parser.add_argument("--model", type=str, default="gpt-4o", help="LLM model name to use")
    
    args = parser.parse_args()
    
    fallback_models = []
    if os.path.exists("config.yaml"):
        import yaml
        with open("config.yaml", "r") as f:
            config = yaml.safe_load(f) or {}
            
        if "ACTIVE_MODEL" in config:
            args.model = config["ACTIVE_MODEL"]
        
        # If there are fallback models or base_url config, we can load them too
        if "llm_routing" in config:
            base_url = config["llm_routing"].get("base_url")
            if base_url:
                os.environ["LITELLM_BASE_URL"] = base_url
                # specific variables for certain providers might be needed
                if "ollama" in args.model.lower():
                    os.environ["OLLAMA_API_BASE"] = base_url
                    
    # Start the background daemon
    daemon_started = False
    if not args.no_daemon:
        proactive_mode = False
        if os.path.exists("config.yaml"):
            import yaml
            with open("config.yaml", "r") as f:
                config = yaml.safe_load(f) or {}
                proactive_mode = config.get("proactive_mode", False)
                
        if proactive_mode:
            logger.info("Starting background daemon...")
            start_scheduler()
            daemon_started = True
            
            # Create a mock job to verify pipeline
            scheduler.add_job(
                execute_scheduled_task,
                trigger='interval',
                minutes=1,
                args=["Perform a basic system health check and report."],
                id='mock_job',
                replace_existing=True
            )
        
    # Start the API server in a separate thread
    api_thread = None
    if not args.no_api:
        logger.info(f"Starting API server on {args.host}:{args.port}...")
        api_thread = threading.Thread(
            target=run_api_server, 
            args=(args.host, args.port), 
            daemon=True
        )
        api_thread.start()
        
    try:
        # Run the async CLI
        await async_cli(model_name=args.model, fallback_models=fallback_models)
    finally:
        if daemon_started:
            logger.info("Stopping background daemon...")
            stop_scheduler()
        # API thread is daemon=True, so it will exit when the main thread exits

if __name__ == "__main__":
    try:
        run_tui_wizard()
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Interrupted by user, shutting down.")
