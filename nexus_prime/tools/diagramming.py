import os
import questionary
from typing import Any, Dict
from .base import BaseTool, register_tool

@register_tool
class DiagrammingTool(BaseTool):
    name = "diagramming"
    description = "Generate architecture blueprints and optionally save them using Mermaid or PlantUML syntax."

    def execute(self, action: str, **kwargs: Any) -> Any:  # type: ignore[override]
        """
        Execute a diagramming operation.

        Args:
            action (str): Action to perform ('generate_mermaid', 'save_diagram').
            **kwargs: Arguments specific to the action.

        Returns:
            Any: The generated diagram syntax or the result of saving.
        """
        if not isinstance(action, str) or not action.strip():
            raise ValueError("The 'action' parameter must be a non-empty string.")

        if action == "generate_mermaid":
            description = kwargs.get("description")
            if not description:
                raise ValueError("The 'description' parameter is required to generate a diagram.")
            
            # The agent is expected to use its LLM capabilities to generate the syntax,
            # this tool can serve as a formatter or placeholder for an external diagram generation API if needed.
            # Here we just return the instruction for the LLM to format it.
            return {"status": "success", "message": f"Please generate Mermaid syntax for: {description}"}

        elif action == "save_diagram":
            content = kwargs.get("content")
            file_path = kwargs.get("file_path")
            
            if not content or not file_path:
                raise ValueError("Parameters 'content' and 'file_path' are required to save a diagram.")

            # Explicit consent is required to save files to disk
            from nexus_prime.core.security_filter import requires_explicit_consent
            if not requires_explicit_consent("diagramming", {"file_path": file_path, "content_length": len(content)}):
                return {"status": "Execution aborted by user or security policy."}

            try:
                # Ensure the directory exists
                os.makedirs(os.path.dirname(os.path.abspath(file_path)), exist_ok=True)
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(content)
                return {"status": "success", "message": f"Diagram saved successfully to {file_path}"}
            except Exception as e:
                raise RuntimeError(f"Failed to save diagram: {e}")

        else:
            raise ValueError(f"Unsupported action: '{action}'")
