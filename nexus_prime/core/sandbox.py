import os
import subprocess
import logging
from pathlib import Path
from typing import Dict, Any

logger = logging.getLogger(__name__)

try:
    import docker  # type: ignore[import-untyped]
    DOCKER_AVAILABLE = True
except ImportError:
    DOCKER_AVAILABLE = False

def get_workspace_dir() -> Path:
    """Get the absolute path to the workspace directory inside the project root."""
    # __file__ is nexus_prime/core/sandbox.py
    # parents[2] is the project root
    project_root = Path(__file__).resolve().parent.parent.parent
    workspace_dir = project_root / "workspace"
    workspace_dir.mkdir(parents=True, exist_ok=True)
    return workspace_dir

def _execute_docker(command: str, timeout: int) -> Dict[str, Any]:
    """Execute a command using Docker."""
    client = docker.from_env()
    workspace_dir = get_workspace_dir()
    
    # Using python:3.10-slim as the sandbox environment
    image = "python:3.10-slim"
    
    try:
        client.images.get(image)
    except docker.errors.ImageNotFound:
        logger.info(f"Pulling Docker image {image}...")
        client.images.pull(image)
        
    container = client.containers.run(
        image,
        command=["sh", "-c", command],
        volumes={str(workspace_dir): {'bind': '/workspace', 'mode': 'rw'}},
        working_dir='/workspace',
        detach=True,
    )
    
    try:
        # Wait for the container to finish with a timeout
        result = container.wait(timeout=timeout)
        exit_code = result['StatusCode']
        logs = container.logs().decode('utf-8')
        
        return {
            "success": exit_code == 0,
            "exit_code": exit_code,
            "output": logs,
            "error": logs if exit_code != 0 else None,
        }
    except Exception as e:
        container.kill()
        return {
            "success": False,
            "exit_code": -1,
            "output": "",
            "error": f"Execution timed out or failed: {str(e)}"
        }
    finally:
        container.remove(force=True)

def _execute_subprocess(command: str, timeout: int) -> Dict[str, Any]:
    """Execute a command using a restricted subprocess fallback."""
    workspace_dir = get_workspace_dir()
    import shlex
    
    try:
        cmd_list = shlex.split(command)
        process = subprocess.run(
            cmd_list,
            shell=False,
            cwd=str(workspace_dir),
            capture_output=True,
            text=True,
            timeout=timeout
        )
        return {
            "success": process.returncode == 0,
            "exit_code": process.returncode,
            "output": process.stdout,
            "error": process.stderr if process.returncode != 0 else None
        }
    except subprocess.TimeoutExpired as e:
        return {
            "success": False,
            "exit_code": -1,
            "output": e.stdout.decode('utf-8') if e.stdout else "",
            "error": f"Execution timed out after {timeout} seconds"
        }
    except Exception as e:
        return {
            "success": False,
            "exit_code": -1,
            "output": "",
            "error": str(e)
        }

def sandbox_execution(command: str, timeout: int = 30) -> Dict[str, Any]:
    """
    Execute a command in a sandboxed environment.
    Prioritizes docker, falls back to restricted subprocess.
    """
    if DOCKER_AVAILABLE:
        try:
            # Verify docker daemon is running
            client = docker.from_env()
            client.ping()
            return _execute_docker(command, timeout)
        except Exception as e:
            logger.warning(f"Docker available but failed to connect/execute, falling back to subprocess. Error: {e}")
            return _execute_subprocess(command, timeout)
    else:
        logger.info("Docker SDK not available, using subprocess fallback.")
        return _execute_subprocess(command, timeout)
