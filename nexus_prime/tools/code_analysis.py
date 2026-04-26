import os
import glob
import re
from typing import Any, Dict, List, Optional
from .base import BaseTool, register_tool
from nexus_prime.core.sandbox import sandbox_execution, get_workspace_dir

@register_tool
class CodeAnalysisTool(BaseTool):
    name = "code_analysis"
    description = "Read codebases, identify patterns, and dynamically evaluate code snippets."

    def execute(self, action: str, **kwargs: Any) -> Any:  # type: ignore[override]
        """
        Execute a code analysis operation.

        Args:
            action (str): The action to perform ('read_file', 'search_pattern', 'evaluate_code').
            **kwargs: Arguments specific to the action.

        Returns:
            Any: The result of the operation.
        """
        if action == "read_file":
            file_path = kwargs.get("file_path")
            if not file_path:
                raise ValueError("The 'file_path' parameter is required for read_file.")
            try:
                workspace_dir = get_workspace_dir()
                resolved_path = os.path.abspath(file_path)
                if not resolved_path.startswith(str(workspace_dir)):
                    raise ValueError("Access denied: file is outside the allowed workspace.")
                
                with open(resolved_path, "r", encoding="utf-8") as f:
                    return {"file_path": resolved_path, "content": f.read()}
            except Exception as e:
                raise RuntimeError(f"Failed to read file '{file_path}': {e}")

        elif action == "search_pattern":
            directory = kwargs.get("directory", ".")
            pattern = kwargs.get("pattern")
            file_glob = kwargs.get("file_glob", "**/*.py")
            if not pattern:
                raise ValueError("The 'pattern' parameter is required for search_pattern.")
            
            results = []
            try:
                compiled_pattern = re.compile(pattern)
                search_path = os.path.join(directory, file_glob)
                for file_path in glob.glob(search_path, recursive=True):
                    if os.path.isfile(file_path):
                        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                            for line_num, line in enumerate(f, 1):
                                if compiled_pattern.search(line):
                                    results.append({
                                        "file": file_path,
                                        "line": line_num,
                                        "content": line.strip()
                                    })
                return {"matches": results}
            except Exception as e:
                raise RuntimeError(f"Failed to search pattern: {e}")

        elif action == "evaluate_code":
            code = kwargs.get("code")
            if not code:
                raise ValueError("The 'code' parameter is required for evaluate_code.")
            
            from nexus_prime.core.security_filter import requires_explicit_consent
            if not requires_explicit_consent("evaluate_code", {"action": "evaluate_code", "code": code}):
                return {"status": "Execution aborted by user or security policy."}
            
            # Save code to a temporary file in the sandbox workspace directory
            workspace_dir = get_workspace_dir()
            temp_file = workspace_dir / "temp_eval.py"
            
            with open(temp_file, "w", encoding="utf-8") as f:
                f.write(code)
            
            # Run in sandbox (which sets cwd to workspace_dir)
            result = sandbox_execution("python temp_eval.py")
            
            # Cleanup
            if temp_file.exists():
                os.remove(temp_file)
                
            return result

        else:
            raise ValueError(f"Unsupported action: '{action}'")
