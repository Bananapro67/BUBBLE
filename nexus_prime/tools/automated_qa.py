import os
import json
from typing import Any, Dict
from .base import BaseTool, register_tool
from nexus_prime.core.sandbox import sandbox_execution, get_workspace_dir

@register_tool
class AutomatedQATool(BaseTool):
    name = "automated_qa"
    description = "Navigate web applications, perform exploratory testing, and output bug reports using agent-browser."

    def execute(self, action: str, **kwargs: Any) -> Any:  # type: ignore[override]
        """
        Execute an automated QA operation.

        Args:
            action (str): The action to perform ('run_test_script', 'browser_command').
            **kwargs: Arguments specific to the action.

        Returns:
            Any: The result of the operation.
        """
        if action == "browser_command":
            command = kwargs.get("command")
            if not command:
                raise ValueError("The 'command' parameter is required for browser_command.")
            
            # Using the agent-browser CLI
            # Since agent-browser is installed on the host, we should ensure the sandbox can run it.
            # If Docker is used, it might not have agent-browser, but the sandbox falls back to subprocess if needed.
            # For pure host-based CLI commands, we can prefix with agent-browser
            
            full_cmd = f"agent-browser {command}"
            result = sandbox_execution(full_cmd)
            return result

        elif action == "run_test_script":
            script_content = kwargs.get("script_content")
            if not script_content:
                raise ValueError("The 'script_content' parameter is required for run_test_script.")
            
            workspace_dir = get_workspace_dir()
            temp_script = workspace_dir / "qa_test_script.sh"
            
            with open(temp_script, "w", encoding="utf-8") as f:
                f.write(script_content)
                
            # Make it executable
            os.chmod(temp_script, 0o755)
            
            result = sandbox_execution("bash qa_test_script.sh")
            
            if temp_script.exists():
                os.remove(temp_script)
                
            return result
            
        else:
            raise ValueError(f"Unsupported action: '{action}'")
