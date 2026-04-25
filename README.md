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

### 2. Clone the Repository
Clone the repository to your local machine:
```bash
git clone <repository_url>
cd nexus_prime
```

### 3. Environment Setup
It is highly recommended to use a virtual environment to manage dependencies securely. Create and activate it:
```bash
python -m venv venv
source venv/bin/activate  # On Windows, use `venv\Scripts\activate`
```

### 4. Install Dependencies
Install the required packages defined in the requirements file:
```bash
pip install -r requirements.txt
```

### 5. Configuration
Copy the example environment configuration file and adjust the values as necessary for your setup:
```bash
cp .env.example .env
```

### 6. Running the Application
Assuming a standard FastAPI setup using Uvicorn, you can start the development server using:
```bash
uvicorn nexus_prime.api.main:app --reload --host 0.0.0.0 --port 8000
```

### 7. Running Tests
Execute the test suite using `pytest`:
```bash
pytest
```
