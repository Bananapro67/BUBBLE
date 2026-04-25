from typing import Any, Dict, List, Optional
from ddgs import DDGS
from .base import BaseTool, register_tool

@register_tool
class WebSearchTool(BaseTool):
    name = "web_search"
    description = "Search the web for information using a query."

    def execute(self, query: str, max_results: int = 5, **kwargs: Any) -> List[Dict[str, str]]:
        """
        Execute a web search.

        Args:
            query (str): The search query.
            max_results (int): The maximum number of results to return. Default is 5.

        Returns:
            List[Dict[str, str]]: A list of dictionaries containing 'title', 'href', and 'body' of the results.
        """
        if not isinstance(query, str) or not query.strip():
            raise ValueError("The 'query' parameter must be a non-empty string.")
        if not isinstance(max_results, int) or max_results <= 0:
            raise ValueError("The 'max_results' parameter must be a positive integer.")

        try:
            with DDGS() as ddgs:
                results = list(ddgs.text(query, max_results=max_results))
            return results
        except Exception as e:
            raise RuntimeError(f"Web search failed: {e}")
