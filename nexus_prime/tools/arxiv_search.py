import urllib.parse
from typing import Any, Dict, List
import httpx
from xml.etree import ElementTree as ET
from .base import BaseTool, register_tool

@register_tool
class ArxivSearchTool(BaseTool):
    name = "arxiv_search"
    description = "Source academic papers and synthesize raw data from arXiv API."

    def execute(self, query: str, max_results: int = 5, **kwargs: Any) -> Dict[str, Any]:  # type: ignore[override]
        """
        Execute an arXiv search.

        Args:
            query (str): The search query (e.g., 'machine learning').
            max_results (int): Maximum number of papers to retrieve. Default is 5.
            **kwargs: Additional parameters.

        Returns:
            Dict[str, Any]: A dictionary containing metadata and summaries of papers.
        """
        if not isinstance(query, str) or not query.strip():
            raise ValueError("The 'query' parameter must be a non-empty string.")
        
        encoded_query = urllib.parse.quote(query)
        api_url = f"http://export.arxiv.org/api/query?search_query=all:{encoded_query}&start=0&max_results={max_results}"

        try:
            with httpx.Client(timeout=30.0) as client:
                response = client.get(api_url)
                response.raise_for_status()
                
            # Parse XML
            root = ET.fromstring(response.text)
            ns = {'atom': 'http://www.w3.org/2005/Atom'}
            
            papers = []
            for entry in root.findall('atom:entry', ns):
                title = entry.find('atom:title', ns)
                summary = entry.find('atom:summary', ns)
                link = entry.find('atom:id', ns)
                published = entry.find('atom:published', ns)
                
                authors = []
                for author in entry.findall('atom:author', ns):
                    name_elem = author.find('atom:name', ns)
                    if name_elem is not None and name_elem.text:
                        authors.append(name_elem.text)
                
                papers.append({
                    "title": title.text.strip().replace('\n', ' ') if title is not None and title.text else "",
                    "summary": summary.text.strip().replace('\n', ' ') if summary is not None and summary.text else "",
                    "url": link.text if link is not None else "",
                    "published": published.text if published is not None else "",
                    "authors": authors
                })
                
            return {"papers": papers}
            
        except httpx.HTTPError as e:
            raise RuntimeError(f"HTTP request to arXiv API failed: {e}")
        except ET.ParseError as e:
            raise RuntimeError(f"Failed to parse arXiv API response: {e}")
        except Exception as e:
            raise RuntimeError(f"ArXiv search failed: {e}")
