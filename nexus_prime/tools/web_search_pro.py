import os
from typing import Any, Dict, List, Optional
import httpx
from .base import BaseTool, register_tool
from ddgs import DDGS
from nexus_prime.core.sandbox import sandbox_execution

@register_tool
class WebSearchProTool(BaseTool):
    name = "web_search_pro"
    description = "Advanced web search to fetch and parse live internet information. Can use Tavily API if configured, otherwise falls back to DuckDuckGo. Can also scrape specific URLs."

    def execute(self, action: str, **kwargs: Any) -> Any:  # type: ignore[override]
        """
        Execute an advanced web search operation.

        Args:
            action (str): The action to perform ('search', 'scrape_url').
            **kwargs: Arguments specific to the action.
                - For 'search': query (str), max_results (int)
                - For 'scrape_url': url (str)

        Returns:
            Any: The search results or page content.
        """
        if action == "search":
            query = kwargs.get("query")
            max_results = kwargs.get("max_results", 5)
            if not query:
                raise ValueError("The 'query' parameter is required for 'search'.")
            
            tavily_key = os.getenv("TAVILY_API_KEY")
            if tavily_key:
                try:
                    response = httpx.post(
                        "https://api.tavily.com/search",
                        json={"api_key": tavily_key, "query": query, "max_results": max_results},
                        timeout=30.0
                    )
                    response.raise_for_status()
                    return response.json()
                except Exception as e:
                    # Fallback to DDGS if Tavily fails
                    pass
            
            # Fallback to DDGS
            try:
                with DDGS() as ddgs:
                    results = list(ddgs.text(query, max_results=max_results))
                return {"results": results}
            except Exception as e:
                raise RuntimeError(f"Web search failed: {e}")

        elif action == "scrape_url":
            url = kwargs.get("url")
            if not url:
                raise ValueError("The 'url' parameter is required for 'scrape_url'.")
            
            # Use agent-browser in sandbox to fetch text
            cmd = f"agent-browser open {url} && agent-browser get text body"
            result = sandbox_execution(cmd, timeout=45)
            
            if result.get("success"):
                return {"url": url, "content": result.get("output")}
            else:
                raise RuntimeError(f"Failed to scrape URL: {result.get('error') or result.get('output')}")
            
        else:
            raise ValueError(f"Unsupported action: '{action}'")
