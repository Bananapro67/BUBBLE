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
        # Placeholder logic
        await asyncio.sleep(0.5)
        current_step = state.plan[state.current_step_index]
        result = {"step": current_step, "status": "success", "output": f"Completed: {current_step}"}
        state.past_actions.append(result)
        return result
        
    async def _review(self, state: AgentState, execute_result: Dict[str, Any]) -> bool:
        """Review the execution result and determine if it was successful."""
        logger.debug("Executing _review phase")
        # Placeholder logic
        await asyncio.sleep(0.3)
        # Assume success for now
        return True
        
    async def _refine(self, state: AgentState) -> None:
        """Refine the plan based on review feedback."""
        logger.debug("Executing _refine phase")
        # Placeholder logic
        await asyncio.sleep(0.3)
        # For now, just increment the step index
        state.current_step_index += 1
        
    async def run(self, user_input: str, max_iterations: int = 10, status_callback=None) -> str:
        """Run the orchestrator loop."""
        state = AgentState(original_query=user_input)
        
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
            
            if status_callback:
                status_callback("refine", state)
            await self._refine(state)
            
            iteration += 1
            
        summary = f"Task completed in {state.current_step_index} steps.\n"
        summary += "Steps executed:\n"
        for action in state.past_actions:
            summary += f"- {action['step']} -> {action['status']}\n"
            
        return summary
