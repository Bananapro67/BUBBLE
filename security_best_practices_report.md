# Security Best Practices Report: Nexus Prime

## Executive Summary
This report details the security vulnerabilities and deviations from best practices found in the `Nexus Prime` project. The application exposes an unauthenticated API endpoint that allows arbitrary task execution via an AI agent. Because the agent has access to tools that can execute arbitrary OS commands, read arbitrary files, and the consent mechanisms are easily bypassed in headless mode, the application is currently vulnerable to **Unauthenticated Remote Code Execution (RCE)**. Immediate remediation is required to secure the API and sandbox the agent's capabilities.

---

## 1. Unauthenticated RCE via `/run` Endpoint and Agent Tools
* **Rule ID**: FASTAPI-AUTH-001, FASTAPI-INJECT-002
* **Severity**: **Critical**
* **Location**: 
  - `nexus_prime/api/server.py` (lines 27-44)
  - `nexus_prime/tools/code_analysis.py` (lines 59-78)
  - `nexus_prime/core/agent_loop.py` (lines 100-217)
* **Evidence**:
  The `/run` endpoint in `server.py` takes user input and passes it to `AgentLoop.run` without any authentication. The agent can invoke the `code_analysis` tool (action: `evaluate_code`), which writes LLM-generated code to `temp_eval.py` and executes it via `sandbox_execution`. Additionally, `_learn_tool` in `agent_loop.py` writes and executes arbitrary Python code. If Docker is unavailable, `sandbox_execution` falls back to `subprocess.run(shell=True)` on the host.
* **Impact**: Any unauthenticated user can send requests to `/run` and execute arbitrary OS commands on the server hosting the API.
* **Fix**: 
  - Implement authentication for all endpoints using `Depends()`.
  - Remove the subprocess fallback in `sandbox_execution` or strictly isolate it.
  - Require explicit user approval for `evaluate_code` and `_learn_tool` actions.
* **Mitigation**: Bind the API server strictly to `127.0.0.1` and do not expose it over the network until auth is implemented.

## 2. Insecure Consent Bypass in Headless Mode
* **Rule ID**: CUSTOM-CONSENT-BYPASS
* **Severity**: **High**
* **Location**: `nexus_prime/core/security_filter.py` (lines 19-21)
* **Evidence**:
  ```python
  headless = os.environ.get("NEXUS_HEADLESS", "false").lower() in ("1", "true", "yes")
  if headless:
      return True
  ```
* **Impact**: In a headless API environment, state-changing actions bypass the consent check, automatically allowing destructive commands.
* **Fix**: Do not automatically return `True` for state-changing actions in headless mode. Instead, require API-level authorization (e.g., token scopes) or fail safely.

## 3. Path Traversal in Code Analysis Tool
* **Rule ID**: FASTAPI-FILES-001
* **Severity**: **High**
* **Location**: `nexus_prime/tools/code_analysis.py` (lines 24-32)
* **Evidence**:
  ```python
  file_path = kwargs.get("file_path")
  with open(file_path, "r", encoding="utf-8") as f:
  ```
* **Impact**: An attacker can instruct the agent to read arbitrary files from the filesystem (e.g., `/etc/passwd`, `.env`) because `file_path` is not sanitized or restricted to a workspace directory.
* **Fix**: Resolve the `file_path` and verify it is a subdirectory of the allowed workspace before opening.

## 4. OS Command Injection via `shell=True`
* **Rule ID**: FASTAPI-INJECT-002
* **Severity**: **High**
* **Location**: 
  - `nexus_prime/tools/terminal_control.py` (lines 41, 55)
  - `nexus_prime/core/sandbox.py` (line 75)
* **Evidence**: `subprocess.Popen(command, shell=True...)` and `subprocess.run(command, shell=True...)`
* **Impact**: Allows command injection if `command` contains unsanitized input.
* **Fix**: Pass arguments as a list instead of a string, and set `shell=False`. If shell features are absolutely required, use strict allowlists and validation.

## 5. Excessive Data Exposure in API Errors
* **Rule ID**: FASTAPI-RESP-001
* **Severity**: **Medium**
* **Location**: `nexus_prime/api/server.py` (lines 42-44)
* **Evidence**:
  ```python
  except Exception as e:
      logger.error(f"Error running task: {e}")
      raise HTTPException(status_code=500, detail=str(e))
  ```
* **Impact**: Exposes internal stack traces, system paths, or configuration details to the end user.
* **Fix**: Return a generic error message (e.g., "Internal Server Error") to the client and log the detailed exception internally.

## 6. OpenAPI Docs Exposed Without Protection
* **Rule ID**: FASTAPI-OPENAPI-001
* **Severity**: **Medium**
* **Location**: `nexus_prime/api/server.py` (line 11)
* **Evidence**: `app = FastAPI(...)` is initialized without disabling docs in production.
* **Impact**: Information disclosure; helps attackers map out the API surface.
* **Fix**: Set `docs_url=None`, `redoc_url=None`, and `openapi_url=None` when running in a production environment, or protect the documentation endpoints.

## 7. Inconsistent Consent Mechanism causing DoS
* **Rule ID**: OPERATIONAL-DOS
* **Severity**: **Low**
* **Location**: 
  - `nexus_prime/tools/github_ops.py` (line 46)
  - `nexus_prime/tools/terminal_control.py` (line 29)
* **Evidence**: These tools directly call `questionary.confirm(...).ask()` instead of using the `requires_explicit_consent` wrapper.
* **Impact**: When the agent is run via the API (headless), `questionary` throws an `EOFError` and crashes the tool execution, leading to a denial of service for those functionalities.
* **Fix**: Refactor all tools to use the central `requires_explicit_consent` method.
