from typing import Any, Dict, List
from .base import BaseTool, register_tool
from nexus_prime.core.memory import VectorMemory, StateMemory

@register_tool
class SessionMemoryTool(BaseTool):
    name = "session_memory"
    description = "Perform full-text searches across ChromaDB and SQLite databases of past conversations to summarize and recall context."

    def execute(self, action: str, **kwargs: Any) -> Any:  # type: ignore[override]
        """
        Execute a session memory query.

        Args:
            action (str): The action to perform ('search_vector', 'get_state').
            **kwargs: Arguments specific to the action.
                - For 'search_vector': query (str), n_results (int)
                - For 'get_state': key (str)

        Returns:
            Any: The retrieved context or state data.
        """
        if action == "search_vector":
            query = kwargs.get("query")
            n_results = kwargs.get("n_results", 5)
            if not query:
                raise ValueError("The 'query' parameter is required for 'search_vector'.")
            
            try:
                memory = VectorMemory()
                results = memory.search(query, n_results=n_results)
                return {"vector_results": results}
            except Exception as e:
                raise RuntimeError(f"Vector memory search failed: {e}")
                
        elif action == "get_state":
            key = kwargs.get("key")
            if not key:
                raise ValueError("The 'key' parameter is required for 'get_state'.")
            
            try:
                state_mem = StateMemory()
                value = state_mem.get(key)
                return {"key": key, "value": value}
            except Exception as e:
                raise RuntimeError(f"State memory retrieval failed: {e}")
                
        else:
            raise ValueError(f"Unsupported action: '{action}'")
