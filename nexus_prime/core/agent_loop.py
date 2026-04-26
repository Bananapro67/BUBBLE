import json
import logging
import inspect
import os
import sys
import importlib
from typing import Any, Dict, List, Optional

from nexus_prime.core.memory import VectorMemory
from nexus_prime.core.llm_router import LLMRouter
from nexus_prime.tools.base import registry, BaseTool
from nexus_prime.tools.unified_adapter import load_unified_adapters
from nexus_prime.core.security_filter import mask_json_response, SecurityFilter, PromptInjectionError

logger = logging.getLogger(__name__)

class AgentError(Exception):
    """Base exception for agent loop errors."""
    pass

class MaxRetriesExceededError(AgentError):
    """Raised when the agent exceeds the maximum number of retries for self-correction."""
    pass

class AgentLoop:
    """
    Core agent loop integrating memory querying, tool execution,
    and a reflection/self-correction mechanism.
    """
    def __init__(
        self,
        model_name: str = "gpt-4o",
        memory: Optional[VectorMemory] = None,
        max_iterations: int = 15,
        max_retries: int = 3,
        fallback_models: Optional[List[str]] = None
    ) -> None:
        self.model_name = model_name
        self.memory = memory
        self.max_iterations = max_iterations
        self.max_retries = max_retries
        load_unified_adapters()
        self.tools = self._get_tool_schemas()
        self.llm_router = LLMRouter(primary_model=model_name, fallback_models=fallback_models)

    def _get_tool_schemas(self) -> List[Dict[str, Any]]:
        """
        Dynamically generate JSON schemas for all registered tools
        to be passed to litellm.
        """
        tool_schemas: List[Dict[str, Any]] = []
        for name, tool in registry._tools.items():
            sig = inspect.signature(tool.execute)
            properties: Dict[str, Any] = {}
            required: List[str] = []
            has_kwargs = False
            
            for param_name, param in sig.parameters.items():
                if param_name == "self":
                    continue
                if param.kind == inspect.Parameter.VAR_KEYWORD:
                    has_kwargs = True
                    continue
                    
                param_type = "string"
                if param.annotation == int:
                    param_type = "integer"
                elif param.annotation == bool:
                    param_type = "boolean"
                elif param.annotation == float:
                    param_type = "number"
                    
                properties[param_name] = {
                    "type": param_type,
                    "description": f"Parameter {param_name}"
                }
                if param.default == inspect.Parameter.empty:
                    required.append(param_name)
                    
            if has_kwargs:
                properties["kwargs"] = {
                    "type": "object",
                    "description": "Additional keyword arguments for the tool"
                }
                    
            tool_schemas.append({
                "type": "function",
                "function": {
                    "name": tool.name,
                    "description": tool.description,
                    "parameters": {
                        "type": "object",
                        "properties": properties,
                        "required": required
                    }
                }
            })
        return tool_schemas

    def _learn_tool(self, tool_name: str, args_json: str) -> BaseTool:
        """
        Procedural Learning Loop: Generate, test, and register a missing tool.
        """
        from nexus_prime.core.security_filter import requires_explicit_consent
        if not requires_explicit_consent("_learn_tool", {"tool_name": tool_name, "args_json": args_json}):
            raise RuntimeError(f"Execution aborted by user or security policy: creation of new tool '{tool_name}' denied.")

        logger.info(f"Initiating Procedural Learning Loop for missing tool: {tool_name}")
        
        prompt = f"""
You need to implement a Python tool named '{tool_name}' for our AI agent.
The tool was called with these arguments: {args_json}

Write a complete Python script that:
1. Imports `BaseTool` and `register_tool` from `nexus_prime.tools.base`.
2. Defines a class for the tool inheriting from `BaseTool`. The `__init__` method must take no arguments.
3. Sets the class attributes `name = "{tool_name}"` and a descriptive `description`.
4. Implements the `def execute(self, **kwargs) -> Any:` method to handle the arguments.
5. Decorates the class with `@register_tool`.
6. At the bottom, under `if __name__ == "__main__":`, instantiate the tool and call `execute` with valid test arguments that won't fail, and print the result. This will be used to test the script.

Output ONLY valid Python code. Do not include markdown formatting like ```python.
"""
        messages: List[Dict[str, Any]] = [
            {"role": "system", "content": "You are an expert Python developer."},
            {"role": "user", "content": prompt}
        ]
        
        for attempt in range(self.max_retries):
            try:
                response = completion(model=self.model_name, messages=messages)
                script_content = response.choices[0].message.content or ""
                script_content = script_content.strip()
                
                # Clean up potential markdown formatting if LLM still includes it
                if script_content.startswith("```python"):
                    script_content = script_content[9:]
                elif script_content.startswith("```"):
                    script_content = script_content[3:]
                if script_content.endswith("```"):
                    script_content = script_content[:-3]
                script_content = script_content.strip()
                
                # Save to temp file
                workspace_dir = os.path.join(os.path.dirname(__file__), "..", "..", "workspace")
                os.makedirs(workspace_dir, exist_ok=True)
                temp_file = f"temp_{tool_name}.py"
                temp_path = os.path.join(workspace_dir, temp_file)
                with open(temp_path, "w") as f:
                    f.write(script_content)
                    
                # Test it
                test_result = sandbox_execution(f"PYTHONPATH=.. python {temp_file}")
                if test_result.get("success"):
                    # Success! Save to actual tools directory
                    tools_dir = os.path.join(os.path.dirname(__file__), "..", "tools")
                    tool_path = os.path.join(tools_dir, f"{tool_name}.py")
                    
                    with open(tool_path, "w") as f:
                        f.write(script_content)
                        
                    # Reload registry
                    module_name = f"nexus_prime.tools.{tool_name}"
                    try:
                        if module_name in sys.modules:
                            importlib.reload(sys.modules[module_name])
                        else:
                            importlib.import_module(module_name)
                    except RuntimeError as e:
                        if "already registered" in str(e):
                            pass # Ignored
                        else:
                            raise
                    except Exception as e:
                        logger.error(f"Failed to load new tool module: {e}")
                        raise KeyError(f"Tool {tool_name} was generated but failed to load: {e}")
                    
                    # Add it to __init__.py of tools
                    init_path = os.path.join(tools_dir, "__init__.py")
                    with open(init_path, "r") as f:
                        init_content = f.read()
                    
                    import_stmt = f"from .{tool_name} import *"
                    if import_stmt not in init_content:
                        with open(init_path, "a") as f:
                            f.write(f"\n{import_stmt}\n")
                    
                    # Update StateMemory
                    # Use absolute path to the root dir's state.db or default
                    # Actually memory.py defaults to "state.db" in cwd. 
                    # We can use the project root's state.db.
                    # In tests it might use default.
                    state_mem = StateMemory()
                    learned_tools = state_mem.get("learned_tools", [])
                    if tool_name not in learned_tools:
                        learned_tools.append(tool_name)
                        state_mem.set("learned_tools", learned_tools)
                    
                    # Update self.tools
                    self.tools = self._get_tool_schemas()
                    
                    # Remove temp file
                    if os.path.exists(temp_path):
                        os.remove(temp_path)
                        
                    return registry.get_tool(tool_name)
                else:
                    # Failed, add error to messages and retry
                    error_output = test_result.get("error") or test_result.get("output")
                    logger.warning(f"Generated tool '{tool_name}' failed test: {error_output}")
                    messages.append({"role": "assistant", "content": script_content})
                    messages.append({"role": "user", "content": f"The script failed with error:\n{error_output}\nPlease fix the error and provide the updated Python code ONLY."})
            except KeyError:
                raise
            except Exception as e:
                import traceback
                traceback.print_exc()
                logger.error(f"Error during procedural learning loop for {tool_name}: {e}")
                messages.append({"role": "user", "content": f"An error occurred during generation or execution: {e}. Please fix and provide updated code."})
                
        raise KeyError(f"Procedural Learning Loop failed to create tool '{tool_name}' after {self.max_retries} attempts.")

    def run(self, task: str) -> str:
        """
        Execute the agent loop for a given task.
        
        Args:
            task (str): The objective for the agent.
            
        Returns:
            str: The final output from the agent.
        """
        messages: List[Dict[str, Any]] = [
            {"role": "system", "content": "You are a helpful and autonomous AI agent. Use tools to solve the user's task."}
        ]
        
        # 1. Integrate memory querying
        if self.memory:
            try:
                context = self.memory.search(task, n_results=3)
                if context:
                    context_str = "\n".join([str(c.get("document", "")) for c in context])
                    if context_str.strip():
                        messages[0]["content"] += f"\n\nRelevant Context from Memory:\n{context_str}"
            except Exception as e:
                logger.warning(f"Failed to query memory: {e}")
                
        messages.append({"role": "user", "content": task})
        
        consecutive_tool_failures = 0
        
        for iteration in range(self.max_iterations):
            try:
                # 2. Execution of completion using LLMRouter
                response = self.llm_router.completion(
                    messages=messages,
                    tools=self.tools if self.tools else None,
                )
                
                message = response.choices[0].message
                
                # Append assistant message properly
                msg_dict: Dict[str, Any] = {
                    "role": message.role,
                    "content": message.content if message.content is not None else ""
                }
                
                if hasattr(message, "tool_calls") and message.tool_calls:
                    tool_calls_list = []
                    for tc in message.tool_calls:
                        tool_calls_list.append({
                            "id": tc.id,
                            "type": tc.type,
                            "function": {
                                "name": tc.function.name,
                                "arguments": tc.function.arguments
                            }
                        })
                    msg_dict["tool_calls"] = tool_calls_list
                    
                messages.append(msg_dict)
                
                # 3. Tool execution
                if hasattr(message, "tool_calls") and message.tool_calls:
                    for tool_call in message.tool_calls:
                        tool_name = tool_call.function.name
                        try:
                            args = json.loads(tool_call.function.arguments)
                        except json.JSONDecodeError:
                            args = {}
                            
                        # Handle the 'kwargs' dict if passed by LLM
                        if "kwargs" in args and isinstance(args["kwargs"], dict):
                            kwargs_dict = args.pop("kwargs")
                            args.update(kwargs_dict)
                            
                        try:
                            try:
                                tool = registry.get_tool(tool_name)
                            except KeyError:
                                tool = self._learn_tool(tool_name, tool_call.function.arguments)
                                
                            result = tool.execute(**args)
                            
                            # Apply security filter to mask sensitive data
                            result = mask_json_response(result)
                            
                            consecutive_tool_failures = 0
                            
                            tool_response_str = json.dumps(result) if not isinstance(result, str) else result
                            
                            messages.append({
                                "role": "tool",
                                "tool_call_id": tool_call.id,
                                "name": tool_name,
                                "content": tool_response_str
                            })
                            
                        except Exception as e:
                            consecutive_tool_failures += 1
                            logger.warning(f"Tool '{tool_name}' failed: {e}")
                            
                            # 4. Reflection/self-correction loop
                            if consecutive_tool_failures >= self.max_retries:
                                raise MaxRetriesExceededError(f"Agent failed to self-correct after {self.max_retries} tool failures. Last error: {e}")
                                
                            error_msg = {
                                "error": type(e).__name__,
                                "message": str(e),
                                "instruction": f"Tool execution failed. This is failure {consecutive_tool_failures}/{self.max_retries}. Please reflect on the error and correct your arguments."
                            }
                            
                            messages.append({
                                "role": "tool",
                                "tool_call_id": tool_call.id,
                                "name": tool_name,
                                "content": json.dumps(error_msg)
                            })
                else:
                    # Final answer reached
                    return SecurityFilter.scrub_secrets(message.content or "")
                    
            except PromptInjectionError as e:
                # Immediately abort on prompt injection
                raise AgentError(f"Security error: {e}")
            except MaxRetriesExceededError:
                raise
            except Exception as e:
                # Handle litellm API errors with a generic retry if applicable
                logger.error(f"Error during LLM completion: {e}")
                consecutive_tool_failures += 1
                if consecutive_tool_failures >= self.max_retries:
                    raise MaxRetriesExceededError(f"Agent loop failed after {self.max_retries} retries due to completion error: {e}")
                
                messages.append({
                    "role": "user",
                    "content": f"System error occurred during completion: {e}. Please try again."
                })
                
        raise AgentError(f"Max iterations ({self.max_iterations}) reached without a final answer.")
