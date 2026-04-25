import subprocess
import questionary
from typing import Any, Dict, Optional
from .base import BaseTool, register_tool

@register_tool
class TerminalControlTool(BaseTool):
    name = "terminal_control"
    description = "Safely run shell commands and background tasks on the host system."

    def execute(self, command: str, background: bool = False, cwd: Optional[str] = None, timeout: int = 60, **kwargs: Any) -> Dict[str, Any]:  # type: ignore[override]
        """
        Execute a shell command.

        Args:
            command (str): The shell command to execute.
            background (bool): Whether to run the command in the background (disown).
            cwd (str, optional): The working directory to execute the command in.
            timeout (int): Timeout in seconds for foreground commands.
            **kwargs: Additional arguments.

        Returns:
            Dict[str, Any]: The result of the execution.
        """
        if not isinstance(command, str) or not command.strip():
            raise ValueError("The 'command' parameter must be a non-empty string.")

        # Explicit consent is required for ALL commands in terminal_control
        consent = questionary.confirm(f"Warning: Terminal Control wants to execute '{command}' on the host system. Proceed?").ask()
        if not consent:
            return {
                "status": "Execution aborted by user.",
                "stdout": "",
                "stderr": "",
                "returncode": 1
            }

        try:
            if background:
                # Run in background
                process = subprocess.Popen(
                    command,
                    shell=True,
                    cwd=cwd,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    start_new_session=True
                )
                return {
                    "status": "started in background",
                    "pid": process.pid
                }
            else:
                # Run in foreground
                result = subprocess.run(
                    command,
                    shell=True,
                    cwd=cwd,
                    capture_output=True,
                    text=True,
                    timeout=timeout
                )
                return {
                    "stdout": result.stdout,
                    "stderr": result.stderr,
                    "returncode": result.returncode
                }

        except subprocess.TimeoutExpired:
            raise RuntimeError(f"Command execution timed out after {timeout} seconds.")
        except Exception as e:
            raise RuntimeError(f"Failed to execute command: {e}")
