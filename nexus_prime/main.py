import asyncio
import argparse
import logging
import sys
import os
import platform
import subprocess
import threading
import uvicorn

from nexus_prime.core.orchestrator import Orchestrator, AgentState
from nexus_prime.core.scheduler import scheduler, start_scheduler, stop_scheduler, execute_scheduled_task
from nexus_prime.core.memory import VectorMemory
from nexus_prime.api.server import app
from nexus_prime.tui import run_tui_wizard
from rich.console import Console
from rich.status import Status
from rich.live import Live
from rich.table import Table
from rich import print as rprint

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def run_api_server(host: str, port: int):
    """Run the FastAPI server using Uvicorn."""
    uvicorn.run(app, host=host, port=port, log_level="warning")

async def async_cli(model_name: str = "gpt-4o", fallback_models: list = None):
    """An asynchronous command-line interface for the agent."""
    console = Console()
    console.print(f"[bold green]Welcome to Nexus Prime CLI![/bold green] Using model: [cyan]{model_name}[/cyan]\nType 'exit' or 'quit' to stop.")
    memory = VectorMemory()
    orchestrator = Orchestrator(model_name=model_name, memory=memory, fallback_models=fallback_models)
    
    loop = asyncio.get_running_loop()
    
    while True:
        try:
            # Run input() in a thread to avoid blocking the asyncio event loop
            user_input = await loop.run_in_executor(None, input, "\nNexus Prime> ")
            user_input = user_input.strip()
            
            if not user_input:
                continue
            
            if user_input.lower() in ['exit', 'quit']:
                console.print("[yellow]Exiting CLI...[/yellow]")
                break
                
            def create_layout(phase: str, state) -> Table:
                table = Table(title="Cognitive Orchestrator Phases")
                table.add_column("Phase", style="cyan")
                table.add_column("Status", style="magenta")
                table.add_column("Details", style="green")
                
                step_idx = min(state.current_step_index + 1, len(state.plan))
                step_info = f"Step {step_idx}/{len(state.plan)}" if state.plan else ""
                
                table.add_row(
                    "Plan",
                    "[bold yellow]Active[/bold yellow]" if phase == "plan" else ("[bold green]Done[/bold green]" if state.plan else "[dim]Pending[/dim]"),
                    f"{len(state.plan)} steps" if state.plan else "Analyzing query..."
                )
                
                table.add_row(
                    "Execute",
                    "[bold yellow]Active[/bold yellow]" if phase == "execute" else ("[bold green]Done[/bold green]" if phase in ["review", "refine", "complete"] or state.current_step_index > 0 else "[dim]Pending[/dim]"),
                    step_info if phase in ["execute", "review", "refine", "complete"] else ""
                )
                
                table.add_row(
                    "Review",
                    "[bold yellow]Active[/bold yellow]" if phase == "review" else ("[bold green]Done[/bold green]" if phase in ["refine", "complete"] or (state.current_step_index > 0 and phase in ["plan", "execute"]) else "[dim]Pending[/dim]"),
                    "Evaluating execution" if phase == "review" else ""
                )
                
                table.add_row(
                    "Refine",
                    "[bold yellow]Active[/bold yellow]" if phase == "refine" else ("[bold green]Done[/bold green]" if phase == "complete" or (state.current_step_index > 0 and phase in ["plan", "execute", "review"]) else "[dim]Pending[/dim]"),
                    "Updating plan" if phase == "refine" else ""
                )
                
                return table
                
            last_state = [AgentState(original_query=user_input)]
            with Live(create_layout("init", last_state[0]), refresh_per_second=4) as live:
                
                def update_status(phase: str, state):
                    last_state[0] = state
                    live.update(create_layout(phase, state))
                
                result = await orchestrator.run(user_input, status_callback=update_status)
                live.update(create_layout("complete", last_state[0]))
                
            console.print(f"\n[bold green]Agent Summary:[/bold green]\n{result}")
            
        except EOFError:
            break
        except KeyboardInterrupt:
            break
        except Exception as e:
            logger.error(f"Error in CLI: {e}")
            console.print(f"[bold red]Error:[/bold red] {e}")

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
