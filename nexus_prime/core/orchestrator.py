from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
import asyncio
import logging
import json
from nexus_prime.tools import registry
from nexus_prime.core.llm_router import LLMRouter

logger = logging.getLogger(__name__)

class AgentState(BaseModel):
    original_query: str
    system_prompt: str = "You are an advanced cognitive orchestrator."
    memory_context: str = ""
    plan: List[str] = Field(default_factory=list)
    current_step_index: int = 0
    past_actions: List[Dict[str, Any]] = Field(default_factory=list)


class Orchestrator:
    def __init__(self, model_name: str = "gpt-4o", memory=None, fallback_models: List[str] = None):
        self.model_name = model_name
        self.memory = memory
        self.fallback_models = fallback_models or []
        
    async def _plan(self, state: AgentState) -> None:
        """Analyze the query and create a multi-step plan."""
        logger.debug("Executing _plan phase")
        
        if state.plan:
            return

        # 1 & 2. Query session_memory and inject into memory_context
        if self.memory:
            try:
                results = self.memory.search(state.original_query, n_results=5)
                context_docs = [res.get("document", "") for res in results if "document" in res]
                state.memory_context = "\n".join(context_docs)
            except Exception as e:
                logger.warning(f"Failed to query memory: {e}")
                
        # 3. Use LLMRouter to prompt the LLM
        router = LLMRouter(self.model_name, fallback_models=self.fallback_models)
        tools_list = registry.list_tools()
        tools_info = json.dumps(tools_list, indent=2)
        
        messages = [
            {"role": "system", "content": state.system_prompt},
            {"role": "user", "content": (
                f"Query: {state.original_query}\n"
                f"Context: {state.memory_context}\n"
                f"Available Tools: {tools_info}\n\n"
                "Please provide a plan as a JSON-formatted array of strings representing discrete steps. "
                "Output ONLY the JSON array, e.g., [\"step 1\", \"step 2\"]."
            )}
        ]
        
        # 4. Parse the structured JSON response
        try:
            # We use a non-async completion wrapper or wait if it's sync. 
            # Wait, router.completion is synchronous based on llm_router.py
            response = router.completion(messages=messages)
            content = response.choices[0].message.content.strip()
            
            if content.startswith("```json"):
                content = content[7:-3].strip()
            elif content.startswith("```"):
                content = content[3:-3].strip()
                
            parsed = json.loads(content)
            if isinstance(parsed, list):
                state.plan = [str(step) for step in parsed]
            elif isinstance(parsed, dict) and "plan" in parsed and isinstance(parsed["plan"], list):
                state.plan = [str(step) for step in parsed["plan"]]
            else:
                raise ValueError("Parsed JSON is not an array")
                
        except Exception as e:
            logger.warning(f"Failed to parse LLM plan or LLM error: {e}")
            # Fallback gracefully
            if not state.plan:
                state.plan = [
                    f"Analyze requirement: {state.original_query}",
                    "Gather necessary context",
                    "Execute the main logic",
                    "Format the final output"
                ]
        
    async def _execute(self, state: AgentState) -> Dict[str, Any]:
        """Execute the current step in the plan."""
        logger.debug("Executing _execute phase")
        
        current_step = state.plan[state.current_step_index]
        
        # Build tools schemas
        tool_schemas = []
        import inspect
        from nexus_prime.core.security_filter import requires_explicit_consent, mask_json_response
        import traceback

        for name, tool in registry._tools.items():
            sig = inspect.signature(tool.execute)
            properties = {}
            required = []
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
                    "description": "Additional keyword arguments"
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
            
        router = LLMRouter(self.model_name, fallback_models=self.fallback_models)
        
        messages = [
            {"role": "system", "content": state.system_prompt},
            {"role": "user", "content": f"Original query: {state.original_query}\nContext: {state.memory_context}\nPast actions: {json.dumps(state.past_actions)}\n\nCurrent step: {current_step}\nPlease select the appropriate tool and arguments to execute this step."}
        ]
        
        tool_name = "none"
        result = "No tool executed"
        status = "error"
        
        try:
            response = router.completion(messages=messages, tools=tool_schemas if tool_schemas else None)
            message = response.choices[0].message
            
            if hasattr(message, "tool_calls") and message.tool_calls:
                tool_call = message.tool_calls[0]
                tool_name = tool_call.function.name
                
                try:
                    args = json.loads(tool_call.function.arguments)
                except json.JSONDecodeError:
                    args = {}
                    
                if "kwargs" in args and isinstance(args["kwargs"], dict):
                    kwargs_dict = args.pop("kwargs")
                    args.update(kwargs_dict)
                    
                if requires_explicit_consent(tool_name, args):
                    tool = registry.get_tool(tool_name)
                    result = tool.execute(**args)
                    result = mask_json_response(result)
                    status = "success"
                else:
                    result = "Execution aborted by user consent check."
                    status = "error"
            else:
                result = message.content or "No tool called and no content provided."
                status = "success"
                
        except Exception as e:
            logger.warning(f"Error during _execute: {e}")
            result = f"{type(e).__name__}: {str(e)}\n{traceback.format_exc()}"
            status = "error"
            
        action_result = {
            "step": current_step,
            "tool": tool_name,
            "status": status,
            "output": result
        }
        
        state.past_actions.append(action_result)
        return action_result
        
    async def _review(self, state: AgentState, execute_result: Dict[str, Any]) -> bool:
        """Review the execution result and determine if it was successful."""
        logger.debug("Executing _review phase")
        
        router = LLMRouter(self.model_name, fallback_models=self.fallback_models)
        current_step = state.plan[state.current_step_index]
        
        messages = [
            {"role": "system", "content": "You are a review assistant. Respond ONLY with 'True' or 'False'."},
            {"role": "user", "content": (
                f"Step: {current_step}\n"
                f"Execution Result: {json.dumps(execute_result)}\n\n"
                "Did this execution successfully accomplish the current step? (True/False)"
            )}
        ]
        
        try:
            response = router.completion(messages=messages)
            content = response.choices[0].message.content.strip().lower()
            return 'true' in content
        except Exception as e:
            logger.warning(f"Error during _review: {e}")
            return execute_result.get("status") != "error"
        
    async def _refine(self, state: AgentState) -> None:
        """Refine the plan based on review feedback."""
        logger.debug("Executing _refine phase")
        
        router = LLMRouter(self.model_name, fallback_models=self.fallback_models)
        current_step = state.plan[state.current_step_index]
        remaining_steps = state.plan[state.current_step_index:]
        past_actions_json = json.dumps(state.past_actions[-1] if state.past_actions else {})
        
        messages = [
            {"role": "system", "content": "You are an expert planner. Output ONLY a JSON array of strings representing the new remaining steps."},
            {"role": "user", "content": (
                f"The current step '{current_step}' failed or needs refinement.\n"
                f"Recent execution result: {past_actions_json}\n"
                f"Original remaining steps: {json.dumps(remaining_steps)}\n\n"
                "Analyze the failure and rewrite the remaining steps in the plan to achieve the overall goal. "
                "Output ONLY a JSON array of strings. Do not include markdown blocks like ```json."
            )}
        ]
        
        try:
            response = router.completion(messages=messages)
            content = response.choices[0].message.content.strip()
            
            if content.startswith("```json"):
                content = content[7:-3].strip()
            elif content.startswith("```"):
                content = content[3:-3].strip()
                
            parsed = json.loads(content)
            if isinstance(parsed, list):
                new_remaining = [str(step) for step in parsed]
                state.plan = state.plan[:state.current_step_index] + new_remaining
            else:
                logger.warning("Parsed JSON for refinement is not an array")
        except Exception as e:
            logger.warning(f"Error during _refine: {e}")
        
    async def run(self, user_input: str, max_iterations: int = 10, status_callback=None) -> str:
        """Run the orchestrator loop."""
        state = AgentState(original_query=user_input)
        refinements_per_step = {}
        
        iteration = 0
        while iteration < max_iterations:
            if status_callback:
                status_callback("plan", state)
            await self._plan(state)
            
            if state.current_step_index >= len(state.plan):
                if status_callback:
                    status_callback("complete", state)
                break
                
            if status_callback:
                status_callback("execute", state)
            execute_result = await self._execute(state)
            
            if status_callback:
                status_callback("review", state)
            is_success = await self._review(state, execute_result)
            
            step_idx = state.current_step_index
            if step_idx not in refinements_per_step:
                refinements_per_step[step_idx] = 0
                
            if execute_result["status"] == "error" or not is_success:
                refinements_per_step[step_idx] += 1
                if refinements_per_step[step_idx] < 3:
                    if status_callback:
                        status_callback("refine", state)
                    await self._refine(state)
                else:
                    state.current_step_index += 1
                    refinements_per_step[step_idx] = 0
            else:
                state.current_step_index += 1
                refinements_per_step[step_idx] = 0
            
            iteration += 1
            
        summary = f"Task completed in {state.current_step_index} steps.\n"
        summary += "Steps executed:\n"
        for action in state.past_actions:
            summary += f"- {action['step']} -> {action['status']}\n"
            
        return summary
