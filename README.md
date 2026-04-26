# Nexus Prime

Nexus Prime is a robust, modular autonomous AI agent designed for proactive background execution, long-term memory synthesis, and self-correcting task execution. It moves beyond simple reactive chat into true proactive autonomy.

## Architecture

The repository is organized into distinct, decoupled components to promote maintainability and scalability:

- **`nexus_prime/core/`**: The foundation of the system. This directory houses the core agent loop, memory systems (ChromaDB and SQLite), and proactive background daemons.
- **`nexus_prime/tools/`**: A dynamic tool registry. Drop a Python tool in here, and the agent automatically learns how to use it.
- **`nexus_prime/api/`**: The presentation layer, containing FastAPI endpoints to expose the underlying agent functionality.
- **`nexus_prime/adapters/`**: Integrations and messaging channels (e.g., Telegram, Discord).
- **`tests/`**: A comprehensive test suite containing unit and integration tests.

## Setup Instructions

We provide a seamless "one-liner" installation process and a beautiful TUI (Terminal User Interface) wizard to guide you through your first setup.

### 1. Prerequisites
- Python 3.11 or higher
- `git`

### 2. Installation Methods

Choose the one-liner installation method that best fits your environment. These scripts will automatically detect your OS, clone the repository, set up a virtual environment, install dependencies, and launch the TUI Wizard.

#### Method A: macOS / Linux (via `curl`)
```bash
curl -sL https://raw.githubusercontent.com/Bananapro67/BUBBLE/main/scripts/setup.sh | bash
```

#### Method B: Windows / WSL2 (via PowerShell)
```powershell
powershell -ExecutionPolicy Bypass -c "irm https://raw.githubusercontent.com/Bananapro67/BUBBLE/main/scripts/setup.ps1 | iex"
```

#### Method C: NPM Global Wrapper (Requires Node.js)
```bash
git clone https://github.com/Bananapro67/BUBBLE.git nexus-prime
cd nexus-prime
npm install -g .
nexus-prime
```

### 3. The TUI Onboarding Wizard

On your very first run (or via the installation scripts above), Nexus Prime will launch a high-fidelity TUI wizard. This wizard will guide you through:
1. **Bootstrap & Detection**: Automatically checking your OS and dependencies.
2. **Security Compact**: A mandatory review of the risks of running an autonomous agent with file system access.
3. **API Selection**: Securely selecting and configuring your LLM provider (e.g., OpenAI, Anthropic, NVIDIA NIM, vLLM).
4. **Messaging Channels**: Setting up Telegram, Discord, or other integrations.
5. **Skills Onboarding**: Enabling specific capabilities (e.g., Web Search, System Ops, GitHub Ops).

### 4. Manual Setup (For Developers)

If you prefer to set up the environment manually:

```bash
# Clone and enter the directory
git clone https://github.com/Bananapro67/BUBBLE.git nexus-prime
cd nexus-prime

# Setup Virtual Environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install Dependencies
pip install -r requirements.txt

# Start the Application (will trigger the TUI Wizard if .env is missing)
PYTHONPATH=. python nexus_prime/main.py
```

### 5. Configuring LLM Providers (e.g., NVIDIA NIM)
Nexus Prime uses `litellm` under the hood, which supports multiple providers.
If you are using an **NVIDIA NIM API Key**, ensure it is added to your `.env` file (the TUI Wizard can do this for you) or export it directly:
```bash
export NVIDIA_NIM_API_KEY="your_nvidia_api_key_here"
```
You can then start the agent specifying the model:
```bash
PYTHONPATH=. python nexus_prime/main.py --model "nvidia_nim/meta/llama-3.1-70b-instruct"
```

### 6. Running Tests
Execute the test suite using `pytest`:
```bash
PYTHONPATH=. pytest
```