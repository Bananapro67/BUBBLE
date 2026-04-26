import json
import logging
import inspect
from typing import Any, Dict, List, Optional

from nexus_prime.core.memory import VectorMemory
from nexus_prime.core.llm_router import LLMRouter
from nexus_prime.tools.base import registry, BaseTool
from nexus_prime.tools.unified_adapter import load_unified_adapters
from nexus_prime.core.security_filter import mask_json_response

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
                            tool = registry.get_tool(tool_name)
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
                    return message.content or ""
                    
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
