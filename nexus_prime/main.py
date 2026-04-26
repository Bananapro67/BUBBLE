import asyncio
import argparse
import logging
import sys
import os
import platform
import subprocess
import threading
import uvicorn
import questionary
import os
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Confirm
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn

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
console = Console()

def run_onboarding():
    """Run the TUI onboarding wizard."""
    if os.path.exists(".onboarding_complete"):
        return
        
    console.print(Panel("[bold cyan]Welcome to Nexus-Prime Omni-Skill Setup[/bold cyan]\nConfigure your agent's capabilities below.", border_style="cyan"))
    
    # Omni-Skill categories
    skills = questionary.checkbox(
        "Select the Omni-Skill tools to enable:",
        choices=[
            questionary.Separator("--- Category A: Software Development & DevOps ---"),
            questionary.Choice("GitHub Ops (github_ops.py) - # TODO: User must set GITHUB_TOKEN in .env", checked=True),
            questionary.Choice("Code Analysis (code_analysis.py)", checked=True),
            questionary.Choice("Automated QA (automated_qa.py)", checked=True),
            questionary.Choice("Terminal Control (terminal_control.py)", checked=True),
            questionary.Separator("--- Category B: Research & Knowledge Management ---"),
            questionary.Choice("Web Search Pro (web_search_pro.py)"),
            questionary.Choice("ArXiv Search (arxiv_search.py)"),
            questionary.Choice("Session Memory (session_memory.py)"),
            questionary.Separator("--- Category C: Productivity & Communication ---"),
            questionary.Choice("Google Workspace (google_workspace.py) - # TODO: Set GOOGLE_CREDENTIALS in .env"),
            questionary.Choice("Email Triage (email_triage.py)"),
            questionary.Choice("Linear Integration (linear_integration.py) - # TODO: Set LINEAR_API_KEY in .env"),
            questionary.Choice("Telephony Ops (telephony_ops.py) - # TODO: Set TWILIO_ACCOUNT_SID in .env"),
            questionary.Separator("--- Category D: Creative & Media ---"),
            questionary.Choice("Diagramming (diagramming.py)"),
            questionary.Choice("YouTube Ops (youtube_ops.py)")
        ]
    ).ask()
    
    if skills is None:
        console.print("[red]Onboarding cancelled. Exiting.[/red]")
        sys.exit(0)
        
    console.print(f"[green]Selected skills:[/green] {', '.join(skills)}")
    
    with open(".onboarding_complete", "w") as f:
        f.write("done")

def run_ingestion(target_dir: str):
    """Run the repo ingestion pipeline with a beautiful TUI progress bar."""
    console.print(Panel(f"[bold cyan]Nexus-Prime Repo Ingestion[/bold cyan]\nTarget: {target_dir}", border_style="cyan"))
    
    engine = RepoIngestionEngine(target_dir=target_dir)
    
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        TaskProgressColumn(),
        console=console
    ) as progress:
        # We simulate the 5 steps conceptually for the UI
        task1 = progress.add_task("[cyan]Scanning and filtering files...", total=100)
        task2 = progress.add_task("[magenta]Embedding and ChromaDB insertion...", total=100)
        task3 = progress.add_task("[yellow]Analyzing Project Architecture...", total=100)
        task4 = progress.add_task("[green]Mapping Dependencies...", total=100)
        task5 = progress.add_task("[blue]Finalizing Context Index...", total=100)
        
        def ui_callback(status_msg: str):
            if "Ingesting" in status_msg:
                pass # Initial state
            elif "Calculating" in status_msg:
                progress.update(task1, completed=100)
            elif "Analyzing" in status_msg:
                progress.update(task2, completed=100)
            elif "Mapping" in status_msg:
                progress.update(task3, completed=100)
            elif "Identifying" in status_msg:
                progress.update(task4, completed=100)

        try:
            result = engine.traverse_and_ingest(progress_callback=ui_callback)
            
            # Ensure all are marked 100% at the end if not already
            progress.update(task1, completed=100)
            progress.update(task2, completed=100)
            progress.update(task3, completed=100)
            progress.update(task4, completed=100)
            progress.update(task5, completed=100)
            
            console.print("\n[bold green]Ingestion Complete![/bold green]")
            console.print(f"Files processed: {result.get('files_processed', 0)}")
            console.print(f"Chunks created: {result.get('chunks_created', 0)}")
            console.print(f"Skipped (binary/unreadable): {result.get('skipped_files', 0)}")
            
        except Exception as e:
            console.print(f"\n[bold red]Ingestion Failed:[/bold red] {e}")
            sys.exit(1)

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
