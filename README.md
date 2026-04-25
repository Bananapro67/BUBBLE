# Nexus Prime

Nexus Prime is a robust, modular backend architecture designed for building scalable APIs, integrating specialized tool-driven workflows, and managing complex business logic.

## Architecture

The repository is organized into distinct, decoupled components to promote maintainability and scalability:

- **`nexus_prime/core/`**: The foundation of the system. This directory houses the core business logic, domain models, foundational shared utilities, and global configurations.
- **`nexus_prime/tools/`**: A dedicated module for specialized, independent tools and external integrations. These tools are designed to be orchestrated by either the core system or directly accessed via the API.
- **`nexus_prime/api/`**: The presentation layer. This typically contains API endpoints (e.g., RESTful routes or GraphQL resolvers) that expose the underlying core functionality and tools to clients.
- **`tests/`**: A comprehensive test suite containing unit, integration, and end-to-end tests to ensure system reliability and prevent regressions.

## Setup Instructions

### 1. Prerequisites
- Python 3.9 or higher
- `git`

### 2. Clone the Repository (Local Setup)
If you are running this locally, clone the repository:
```bash
git clone <repository_url>
cd BUBBLE
```
*(Note: If you are using GitHub Codespaces, the repository is already cloned and you can skip this step.)*

### 3. Environment Setup
Create and activate a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows, use `venv\Scripts\activate`
```

### 4. Install Dependencies
Install the required packages defined in the requirements file:
```bash
pip install -r requirements.txt
```

### 5. Configuration & LLM Providers
Copy the example environment configuration file:
```bash
cp .env.example .env
```

**Configuring the LLM (e.g., NVIDIA NIM, OpenAI, etc.):**
Nexus Prime uses `litellm` under the hood, which supports multiple providers.
If you are using an **NVIDIA NIM API Key**, add it to your `.env` file or export it directly:
```bash
export NVIDIA_NIM_API_KEY="your_nvidia_api_key_here"
```
You can then instantiate the agent with an NVIDIA model, for example: `AgentLoop(model_name="nvidia_nim/meta/llama-3.1-70b-instruct")`.

### 6. Running the Application
Nexus Prime combines an asynchronous CLI, a background daemon, and a FastAPI server. Start the complete system by running:
```bash
PYTHONPATH=. python nexus_prime/main.py
```
To run it with an NVIDIA NIM model:
```bash
PYTHONPATH=. python nexus_prime/main.py --model "nvidia_nim/meta/llama-3.1-70b-instruct"
```

This will:
- Start the interactive Agent CLI in your terminal.
- Run the FastAPI server on `http://127.0.0.1:8000` (in the background).
- Start the proactive daemon (e.g., Daily Synthesis tasks).

*(Note: You can pass `--no-api` or `--no-daemon` to disable specific components).*

### 7. Running Tests
Execute the test suite using `pytest`:
```bash
PYTHONPATH=. pytest
```
