import os
import sys
import platform
import subprocess
try:
    import yaml
except ImportError:
    yaml = None

try:
    import questionary
except ImportError:
    questionary = None

try:
    import requests
except ImportError:
    requests = None

try:
    from rich.console import Console
    from rich.panel import Panel
    from rich.text import Text
    from rich.layout import Layout
    from rich.table import Table
except ImportError:
    Console = None
    Panel = None
    Text = None
    Layout = None
    Table = None

console = Console() if Console else None

def get_os_info():
    os_name = platform.system().lower()
    if os_name == "darwin":
        return "macos"
    elif os_name == "linux":
        if "microsoft" in platform.uname().release.lower():
            return "wsl2"
        return "linux"
    elif os_name == "windows":
        return "windows"
    return os_name

def check_dependencies():
    deps = {
        "Python": sys.version.split()[0],
        "Git": None,
    }
    try:
        git_version = subprocess.check_output(["git", "--version"], stderr=subprocess.STDOUT).decode("utf-8").strip()
        deps["Git"] = git_version.replace("git version ", "")
    except Exception:
        pass
    return deps

def phase_1_bootstrap():
    console.clear()
    # Splash Screen
    splash = Text("NEXUS-PRIME INSTALLER", style="bold red", justify="left")
    splash.append("\nWelcome to the command line: where dreams compile and confidence segfaults.\nmodern installer mode", style="dim")
    console.print(Panel(splash, border_style="red", padding=(1, 2)))
    
    os_info = get_os_info()
    deps = check_dependencies()
    
    console.print(f"[green]✔[/green] nexus-prime bootstrapped (verified)")
    console.print(f"[green]✔[/green] Detected: {os_info}\n")
    
    console.print("[bold red]Install plan[/bold red]\n")
    
    table = Table(show_header=False, box=None)
    table.add_column("Property", style="dim")
    table.add_column("Value", style="bold white")
    table.add_row("OS", os_info)
    table.add_row("Install method", "python")
    table.add_row("Requested version", "latest")
    console.print(table)
    console.print()
    
    console.print("[bold red][1/7] Preparing environment[/bold red]\n")
    
    if deps["Python"]:
        console.print(f"[green]✔[/green] Python {deps['Python']} found")
    else:
        console.print(f"[red]✗[/red] Python not found")
        
    if deps["Git"]:
        console.print(f"[green]✔[/green] Git {deps['Git']} already installed")
    else:
        console.print(f"[red]✗[/red] Git not found")
    
    console.print()

def phase_2_security():
    console.print("[bold red][2/7] Security Onboarding[/bold red]\n")
    
    warning_text = (
        "Security warning - please read.\n\n"
        "Nexus-Prime is a highly capable autonomous agent. Expect sharp edges.\n"
        "This bot can read files, write to your filesystem, and run bash commands if tools are enabled.\n"
        "A bad prompt can trick it into doing unsafe things.\n\n"
        "If you're not comfortable with basic security and access control, don't run Nexus-Prime.\n"
        "Ask someone experienced to help before enabling tools or exposing it to the internet.\n\n"
        "Recommended baseline:\n"
        "- Pairing/allowlists + mention gating.\n"
        "- Sandbox + least-privilege tools.\n"
        "- Keep secrets out of the agent's reachable filesystem.\n"
        "- Use the strongest available model for any bot with tools or untrusted inboxes.\n\n"
        "Must read: https://docs.nexusprime.ai/security"
    )
    console.print(Panel(warning_text, style="dim", border_style="dim", title="[bold red]Security[/bold red]", title_align="left", padding=(1, 2)))
    
    proceed = questionary.select(
        "I understand this is powerful and inherently risky. Continue?",
        choices=[
            questionary.Choice("Yes", value=True),
            questionary.Choice("No", value=False)
        ]
    ).ask()
    
    if not proceed:
        console.print("\n[red]Aborting installation. Stay safe![/red]")
        sys.exit(0)

import urllib.error

def check_local_model_health(base_url: str) -> bool:
    if not requests:
        return False
    try:
        console.print(f"[dim]Checking health for {base_url}...[/dim]")
        # A simple health check to see if the server responds
        response = requests.get(f"{base_url}/health", timeout=3)
        if response.status_code == 200:
            return True
        # fallback to checking root
        response = requests.get(base_url, timeout=3)
        return response.status_code in [200, 401, 403, 404] # 4xx means it's running but needs auth/path
    except Exception:
        return False

def phase_3_api_selection():
    console.print("\n[bold red][3/7] Configuration Mode & API Selection[/bold red]\n")
    
    config_mode = questionary.select(
        "Select configuration mode:",
        choices=[
            questionary.Choice("QuickStart (Automated defaults)", value="quickstart"),
            questionary.Choice("Manual (Detailed config)", value="manual")
        ]
    ).ask()
    
    console.print("\n[bold cyan]Select Primary LLM Provider Category:[/bold cyan]")
    provider_category = questionary.select(
        "Choose a category:",
        choices=[
            "Tier 1 Cloud Providers (OpenAI, Anthropic, Google)",
            "High-Speed/Inference APIs (Groq, Together AI, DeepSeek)",
            "Aggregators (OpenRouter)",
            "Local / Privacy-First (Ollama, LM Studio, vLLM)",
            "Custom"
        ]
    ).ask()

    # Determine default based on category
    default_model = "gpt-4o"
    if "Cloud" in provider_category:
        default_model = "gpt-4o"
    elif "High-Speed" in provider_category:
        default_model = "groq/llama3-8b-8192"
    elif "Aggregators" in provider_category:
        default_model = "openrouter/auto"
    elif "Local" in provider_category:
        default_model = "ollama/mistral"

    active_model = questionary.text(
        f"Enter the exact model name for the selected category:",
        default=default_model
    ).ask()

    base_url = None
    if "Local" in provider_category or "ollama" in active_model or "vllm" in active_model:
        base_url = questionary.text(
            f"Local model detected ({active_model}). Enter base URL for health check (e.g., http://localhost:11434):",
            default="http://localhost:11434"
        ).ask()
        if base_url:
            is_healthy = check_local_model_health(base_url)
            if is_healthy:
                console.print(f"[green]✔[/green] Local model server at {base_url} is reachable.")
            else:
                console.print(f"[red]✗[/red] [!] Local inference server not detected. Please ensure Ollama/LM Studio is running at {base_url}.")
                retry = questionary.confirm("Do you want to continue anyway?").ask()
                if not retry:
                    console.print("[red]Aborting API setup. Please start your local server and run again.[/red]")
                    sys.exit(1)

    # Ask for API keys
    providers = [
        "OpenAI",
        "Anthropic",
        "Google",
        "Groq",
        "OpenRouter",
        "Custom Provider",
        "Skip for now"
    ]
    
    selected_providers = questionary.checkbox(
        "Model/auth provider for API keys (Select all that apply):",
        choices=[questionary.Choice(p) for p in providers]
    ).ask()
    
    env_updates = {}
    if selected_providers and "Skip for now" not in selected_providers:
        for provider in selected_providers:
            while True:
                key = questionary.password(f"Enter API Key for {provider} (or press Enter to skip):").ask()
                if key:
                    if provider == "OpenAI":
                        env_updates["OPENAI_API_KEY"] = key
                    elif provider == "Anthropic":
                        env_updates["ANTHROPIC_API_KEY"] = key
                    elif provider == "Google":
                        env_updates["GEMINI_API_KEY"] = key
                    else:
                        env_key = f"{provider.upper().replace(' ', '_')}_API_KEY"
                        env_updates[env_key] = key
                    break
                else:
                    retry = questionary.confirm(f"API key for {provider} cannot be empty. Retry?").ask()
                    if not retry:
                        break
    
    # Save to .env
    with open(".env", "a" if os.path.exists(".env") else "w") as f:
        for k, v in env_updates.items():
            f.write(f'{k}="{v}"\n')
            
    # Save model selection to config.yaml
    if os.path.exists("config.yaml"):
        with open("config.yaml", "r") as f:
            config = yaml.safe_load(f) or {}
    else:
        config = {}
        
    config["ACTIVE_MODEL"] = active_model
    config["llm_routing"] = {
        "provider_category": provider_category,
        "model_name": active_model,
        "base_url": base_url
    }
    
    with open("config.yaml", "w") as f:
        yaml.dump(config, f)

def phase_4_messaging():
    console.print("\n[bold red][4/7] Select Messaging Channel[/bold red]\n")
    
    channels = [
        "Telegram (Bot API)",
        "WhatsApp (QR link)",
        "Discord (Bot API)",
        "Slack (Socket Mode)",
        "Skip for now"
    ]
    
    selected_channel = questionary.select(
        "Select channel (QuickStart):",
        choices=[questionary.Choice(c) for c in channels]
    ).ask()
    
    channel_config = {"channel": "terminal"} # default
    
    if selected_channel != "Skip for now":
        if "Telegram" in selected_channel:
            token = questionary.password("Enter Telegram Bot Token:").ask()
            with open(".env", "a") as f:
                f.write(f'TELEGRAM_BOT_TOKEN="{token}"\n')
            channel_config["channel"] = "telegram"
            # Create adapter placeholder
            adapter_path = "nexus_prime/adapters/telegram.py"
            os.makedirs(os.path.dirname(adapter_path), exist_ok=True)
            with open(adapter_path, "w") as f:
                f.write("# Telegram Adapter Placeholder\n")
        elif "Discord" in selected_channel:
            token = questionary.password("Enter Discord Bot Token:").ask()
            with open(".env", "a") as f:
                f.write(f'DISCORD_BOT_TOKEN="{token}"\n')
            channel_config["channel"] = "discord"
            adapter_path = "nexus_prime/adapters/discord.py"
            os.makedirs(os.path.dirname(adapter_path), exist_ok=True)
            with open(adapter_path, "w") as f:
                f.write("# Discord Adapter Placeholder\n")
    
    # Save to config.yaml
    config = {}
    if os.path.exists("config.yaml"):
        with open("config.yaml", "r") as f:
            config = yaml.safe_load(f) or {}
            
    config["messaging"] = channel_config
    
    with open("config.yaml", "w") as f:
        yaml.dump(config, f)

def phase_5_app_store():
    console.print("\n[bold red][5/7] App Store Integrations[/bold red]\n")
    
    categories = {
        "Productivity": [
            ("Notion", "📓"),
            ("Google Drive", "📁"),
            ("Jira", "🎫")
        ],
        "Communication": [
            ("Slack", "💬"),
            ("Discord", "🎮"),
            ("Telegram", "✈️")
        ],
        "DevOps": [
            ("GitHub", "🐙"),
            ("GitLab", "🦊"),
            ("Docker", "🐳")
        ],
        "System & Utilities": [
            ("web_search", "🌐"),
            ("system_ops", "💻"),
            ("1password", "🔑"),
            ("apple-notes", "📝"),
            ("obsidian", "💎")
        ]
    }
    
    choices = [questionary.Choice("Skip for now (Continue without enabling apps)", value="Skip")]
    
    for category, apps in categories.items():
        choices.append(questionary.Separator(f"\n--- {category} ---"))
        for app, icon in apps:
            name = f"{icon} {app}"
            choices.append(questionary.Choice(name, value=app))
            
    selected_apps = questionary.checkbox(
        "Select apps to enable:",
        choices=choices
    ).ask()
    
    if selected_apps and "Skip" not in selected_apps:
        from nexus_prime.core.auth_vault import AuthVault
        vault = AuthVault()
        
        enabled_apps = []
        for app in selected_apps:
            key = questionary.password(f"Enter API Key / Token for {app} (or press Enter to skip):").ask()
            if key:
                vault.save(app.lower(), key)
                enabled_apps.append(app)
                console.print(f"[green]✔[/green] Saved credentials for {app} in AuthVault.")
            else:
                console.print(f"[yellow]⚠[/yellow] Skipped credentials for {app}.")
                
        # Update config.yaml with enabled apps
        if os.path.exists("config.yaml"):
            with open("config.yaml", "r") as f:
                config = yaml.safe_load(f) or {}
        else:
            config = {}
            
        config["apps"] = enabled_apps
        
        with open("config.yaml", "w") as f:
            yaml.dump(config, f)

def phase_6_proactive():
    console.print("\n[bold red][6/7] Proactive Mode & Scheduled Tasks[/bold red]\n")
    
    proactive_mode = questionary.select(
        "Enable Proactive Mode (Background Tasks)?",
        choices=[
            questionary.Choice("Yes", value=True),
            questionary.Choice("No", value=False)
        ]
    ).ask()
    
    table = Table(title="Scheduled Tasks Preview")
    table.add_column("Task ID", style="cyan", no_wrap=True)
    table.add_column("Trigger", style="magenta")
    table.add_column("Action", style="green")
    
    if proactive_mode:
        table.add_row("daily_synthesis", "cron (23:59)", "Synthesize memory events")
        table.add_row("system_audit", "interval (12h)", "Check system health")
        table.add_row("mock_job", "interval (1m)", "Mock job for testing")
        console.print(table)
    else:
        console.print("[dim]Proactive mode is disabled. No tasks scheduled.[/dim]")
        
    if os.path.exists("config.yaml"):
        with open("config.yaml", "r") as f:
            config = yaml.safe_load(f) or {}
    else:
        config = {}
        
    config["proactive_mode"] = proactive_mode
    
    with open("config.yaml", "w") as f:
        yaml.dump(config, f)

def phase_7_hatch():
    console.print("\n[bold red][7/7] Finalizing Setup[/bold red]\n")
    
    summary_text = (
        "Gateway port: 8000\n"
        "Gateway bind: Loopback (127.0.0.1)\n"
        "Direct to chat channels."
    )
    console.print(Panel(summary_text, title="[bold cyan]QuickStart[/bold cyan]", title_align="left", border_style="cyan", padding=(1, 2), expand=False))
    
    hatch_choice = questionary.select(
        "How do you want to hatch your bot?",
        choices=[
            questionary.Choice("Hatch in TUI (recommended)", value="hatch"),
            questionary.Choice("Do this later (Abort)", value="abort")
        ]
    ).ask()
    
    if hatch_choice == "abort":
        console.print("\n[yellow]Setup saved. You can run the bot later.[/yellow]")
        sys.exit(0)
    else:
        console.print("\n[green]Hatching Nexus-Prime...[/green]\n")
        # Ensure .env is marked as configured
        with open(".env", "a") as f:
            f.write("\n# SETUP_COMPLETE=true\n")

def run_tui_wizard():
    if os.path.exists(".env") and "SETUP_COMPLETE=true" in open(".env").read():
        return

    if not sys.stdin.isatty():
        if console:
            console.print("[yellow]Interactive setup requires a TTY.[/yellow]")
            console.print("Re-run from an interactive terminal, for example:")
            console.print("  PYTHONPATH=. python nexus_prime/main.py")
        else:
            print("Interactive setup requires a TTY.")
            print("Re-run from an interactive terminal, for example:")
            print("  PYTHONPATH=. python nexus_prime/main.py")
        sys.exit(0)

    try:
        if not console or not questionary or not yaml:
            print("Interactive setup dependencies are missing.")
            print("Install requirements and re-run from an interactive terminal, for example:")
            print("  pip install -r requirements.txt")
            print("  PYTHONPATH=. python nexus_prime/main.py")
            sys.exit(1)
        phase_1_bootstrap()
        phase_2_security()
        phase_3_api_selection()
        phase_4_messaging()
        phase_5_app_store()
        phase_6_proactive()
        phase_7_hatch()
    except EOFError:
        if console:
            console.print("[yellow]Interactive setup requires a TTY.[/yellow]")
            console.print("Re-run from an interactive terminal, for example:")
            console.print("  PYTHONPATH=. python nexus_prime/main.py")
        else:
            print("Interactive setup requires a TTY.")
            print("Re-run from an interactive terminal, for example:")
            print("  PYTHONPATH=. python nexus_prime/main.py")
        sys.exit(0)
    except KeyboardInterrupt:
        if console:
            console.print("\n[red]Setup interrupted by user. Aborting.[/red]")
        else:
            print("Setup interrupted by user. Aborting.")
        sys.exit(1)

if __name__ == "__main__":
    run_tui_wizard()
