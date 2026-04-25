from typing import Any, Dict, List
from .base import BaseTool, register_tool
import chromadb
from chromadb.config import Settings

@register_tool
class RepoChatTool(BaseTool):
    name = "repo_chat"
    description = "Semantically query the ingested codebase to find relevant code snippets and architecture context."

    def __init__(self, collection_name: str = "nexus_code_context", persist_dir: str = "chroma_db"):
        super().__init__()
        self.collection_name = collection_name
        self.persist_dir = persist_dir
        # Initialize client
        self.chroma_client = chromadb.PersistentClient(path=self.persist_dir)
        self.collection = self.chroma_client.get_or_create_collection(
            name=self.collection_name,
            metadata={"hnsw:space": "cosine"}
        )

    def execute(self, query: str, max_results: int = 5, **kwargs: Any) -> Dict[str, Any]:  # type: ignore[override]
        """
        Execute a semantic search against the ingested codebase.

        Args:
            query (str): The natural language query (e.g., 'Where is the authentication middleware located?').
            max_results (int): Maximum number of code snippets to return.
            **kwargs: Additional parameters.

        Returns:
            Dict[str, Any]: A dictionary containing the top relevant code snippets and their file paths.
        """
        if not isinstance(query, str) or not query.strip():
            raise ValueError("The 'query' parameter must be a non-empty string.")

        try:
            results = self.collection.query(
                query_texts=[query],
                n_results=max_results
            )

            formatted_results: List[Dict[str, Any]] = []
            if results and results.get("documents"):
                docs_raw = results.get("documents")
                docs = docs_raw[0] if docs_raw else []
                
                metadatas_raw = results.get("metadatas")
                metadatas = metadatas_raw[0] if metadatas_raw else [None] * len(docs)  # type: ignore
                
                distances_raw = results.get("distances")
                distances = distances_raw[0] if distances_raw else [None] * len(docs)  # type: ignore

                for doc, meta, dist in zip(docs, metadatas, distances):
                    file_path = meta.get("file_path", "unknown") if meta else "unknown"
                    formatted_results.append({
                        "file_path": file_path,
                        "snippet": doc,
                        "relevance_score": dist
                    })

            return {"results": formatted_results}

        except Exception as e:
            raise RuntimeError(f"Repo-Chat search failed: {e}")
