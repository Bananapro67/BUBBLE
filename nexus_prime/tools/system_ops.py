import os
import subprocess
from typing import Any, Dict
from .base import BaseTool, register_tool

@register_tool
class FileReadTool(BaseTool):
    name = "file_read"
    description = "Read the contents of a file."

    def execute(self, file_path: str, **kwargs: Any) -> str:
        """
        Read content from a specified file.

        Args:
            file_path (str): The path to the file.

        Returns:
            str: The content of the file.
        """
        if not isinstance(file_path, str) or not file_path.strip():
            raise ValueError("The 'file_path' parameter must be a valid non-empty string.")

        if not os.path.exists(file_path):
            raise FileNotFoundError(f"The file '{file_path}' does not exist.")

        try:
            with open(file_path, "r", encoding="utf-8") as f:
                return f.read()
        except Exception as e:
            raise RuntimeError(f"Failed to read file '{file_path}': {e}")

@register_tool
class FileWriteTool(BaseTool):
    name = "file_write"
    description = "Write content to a file."

    def execute(self, file_path: str, content: str, append: bool = False, **kwargs: Any) -> str:
        """
        Write or append content to a specified file.

        Args:
            file_path (str): The path to the file.
            content (str): The content to write.
            append (bool): Whether to append to the file instead of overwriting. Default is False.

        Returns:
            str: Success message.
        """
        if not isinstance(file_path, str) or not file_path.strip():
            raise ValueError("The 'file_path' parameter must be a valid non-empty string.")
        if not isinstance(content, str):
            raise ValueError("The 'content' parameter must be a string.")

        mode = "a" if append else "w"
        try:
            # Ensure the directory exists
            os.makedirs(os.path.dirname(os.path.abspath(file_path)), exist_ok=True)
            with open(file_path, mode, encoding="utf-8") as f:
                f.write(content)
            return f"Successfully wrote to '{file_path}'."
        except Exception as e:
            raise RuntimeError(f"Failed to write to file '{file_path}': {e}")

@register_tool
class BashExecuteTool(BaseTool):
    name = "bash_execute"
    description = "Execute a bash command and return its output."

    def execute(self, command: str, cwd: str = None, timeout: int = 30, **kwargs: Any) -> Dict[str, Any]:
        """
        Execute a bash command.

        Args:
            command (str): The bash command to execute.
            cwd (str, optional): The working directory to execute the command in.
            timeout (int): The timeout in seconds. Default is 30.

        Returns:
            Dict[str, Any]: A dictionary with 'stdout', 'stderr', and 'returncode'.
        """
        if not isinstance(command, str) or not command.strip():
            raise ValueError("The 'command' parameter must be a non-empty string.")

        try:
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
