import asyncio
import argparse
import logging
import sys
import threading
import uvicorn
import questionary
import os
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Confirm

from nexus_prime.core.agent_loop import AgentLoop
from nexus_prime.core.proactive import create_default_scheduler
from nexus_prime.core.memory import VectorMemory
from nexus_prime.api.server import app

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

def run_api_server(host: str, port: int):
    """Run the FastAPI server using Uvicorn."""
    uvicorn.run(app, host=host, port=port, log_level="warning")

async def async_cli(model_name: str):
    """An asynchronous command-line interface for the agent."""
    console.print(Panel(f"Welcome to Nexus Prime CLI! Using model: {model_name}\nType 'exit' or 'quit' to stop.", style="bold green"))
    memory = VectorMemory()
    agent = AgentLoop(model_name=model_name, memory=memory)
    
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
                
            console.print("[cyan]Processing...[/cyan]")
            # AgentLoop.run is synchronous, run it in executor
            result = await loop.run_in_executor(None, agent.run, user_input)
            console.print(Panel(f"Agent: {result}", style="bold blue"))
            
        except EOFError:
            break
        except KeyboardInterrupt:
            break
        except Exception as e:
            logger.error(f"Error in CLI: {e}")
            console.print(Panel(f"Error: {e}", style="bold red", title="Security / System Exception"))

async def main():
    parser = argparse.ArgumentParser(description="Nexus Prime Agent System")
    parser.add_argument("--host", type=str, default="127.0.0.1", help="API server host")
    parser.add_argument("--port", type=int, default=8000, help="API server port")
    parser.add_argument("--no-api", action="store_true", help="Disable API server")
    parser.add_argument("--no-daemon", action="store_true", help="Disable background daemon")
    parser.add_argument("--model", type=str, default="gpt-4o", help="LLM model name to use (e.g. nvidia_nim/meta/llama-3.1-70b-instruct)")
    
    args = parser.parse_args()
    
    # Run TUI Onboarding
    run_onboarding()
    
    # Start the background daemon
    scheduler = None
    if not args.no_daemon:
        logger.info("Starting background daemon...")
        scheduler = create_default_scheduler()
        scheduler.start()
        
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
        await async_cli(model_name=args.model)
    finally:
        if scheduler:
            logger.info("Stopping background daemon...")
            scheduler.stop()
        # API thread is daemon=True, so it will exit when the main thread exits

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Interrupted by user, shutting down.")
