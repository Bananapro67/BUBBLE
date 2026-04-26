import json
import logging
import sqlite3
import uuid
from typing import Any, Dict, List, Optional

import chromadb
from chromadb.api import ClientAPI
from chromadb.api.models.Collection import Collection

logger = logging.getLogger(__name__)

class MemoryError(Exception):
    """Base exception for memory operations."""
    pass

class VectorMemoryError(MemoryError):
    """Exception for VectorMemory operations."""
    pass

class StateMemoryError(MemoryError):
    """Exception for StateMemory operations."""
    pass


class VectorMemory:
    """
    Vector memory implementation using ChromaDB.
    Provides semantic search and storage capabilities for embeddings.
    """
    
    def __init__(self, persist_directory: str = "./chroma_db", collection_name: str = "default_collection"):
        """
        Initialize the VectorMemory with a persistent ChromaDB client.
        
        Args:
            persist_directory (str): Directory to store ChromaDB data.
            collection_name (str): Name of the collection to use.
        """
        try:
            self.client: ClientAPI = chromadb.PersistentClient(path=persist_directory)
            self.collection: Collection = self.client.get_or_create_collection(name=collection_name)
        except Exception as e:
            logger.error(f"Failed to initialize VectorMemory: {e}")
            raise VectorMemoryError(f"Initialization failed: {e}") from e

    def add(self, document: str, metadata: Optional[Dict[str, Any]] = None, doc_id: Optional[str] = None) -> str:
        """
        Add a document to the vector memory.
        
        Args:
            document (str): The text document to store.
            metadata (Optional[Dict[str, Any]]): Associated metadata.
            doc_id (Optional[str]): Unique identifier for the document.
            
        Returns:
            str: The document ID.
        """
        if not document:
            raise VectorMemoryError("Document cannot be empty")
            
        if doc_id is None:
            doc_id = str(uuid.uuid4())
            
        try:
            self.collection.add(
                documents=[document],
                metadatas=[metadata] if metadata else None,
                ids=[doc_id]
            )
            return doc_id
        except Exception as e:
            logger.error(f"Failed to add document {doc_id}: {e}")
            raise VectorMemoryError(f"Failed to add document: {e}") from e

    def search(self, query: str, n_results: int = 5) -> List[Dict[str, Any]]:
        """
        Search for semantically similar documents.
        
        Args:
            query (str): The search query.
            n_results (int): Number of results to return.
            
        Returns:
            List[Dict[str, Any]]: A list of matching documents and their metadata.
        """
        if not query:
            raise VectorMemoryError("Query cannot be empty")
            
        try:
            results = self.collection.query(
                query_texts=[query],
                n_results=n_results
            )
            
            formatted_results = []
            if results and results.get("documents"):
                docs_raw = results.get("documents")
                docs = docs_raw[0] if docs_raw else []
                metadatas_raw = results.get("metadatas")
                metadatas = metadatas_raw[0] if metadatas_raw else [None] * len(docs)  # type: ignore
                ids_raw = results.get("ids")
                ids = ids_raw[0] if ids_raw else []
                distances_raw = results.get("distances")
                distances = distances_raw[0] if distances_raw else [None] * len(docs)  # type: ignore
                
                for doc, meta, doc_id, dist in zip(docs, metadatas, ids, distances):
                    formatted_results.append({
                        "id": doc_id,
                        "document": doc,
                        "metadata": meta,
                        "distance": dist
                    })
            return formatted_results
        except Exception as e:
            logger.error(f"Failed to search query '{query}': {e}")
            raise VectorMemoryError(f"Failed to search: {e}") from e

    def delete(self, doc_id: str) -> bool:
        """
        Delete a document by its ID.
        
        Args:
            doc_id (str): The ID of the document to delete.
            
        Returns:
            bool: True if deleted successfully.
        """
        if not doc_id:
            raise VectorMemoryError("Document ID cannot be empty")
            
        try:
            self.collection.delete(ids=[doc_id])
            return True
        except Exception as e:
            logger.error(f"Failed to delete document {doc_id}: {e}")
            raise VectorMemoryError(f"Failed to delete document: {e}") from e


class StateMemory:
    """
    State memory implementation using SQLite.
    Provides key-value storage for application state.
    """
    
    def __init__(self, db_path: str = "state.db", table_name: str = "state_memory"):
        """
        Initialize the StateMemory with a SQLite database.
        
        Args:
            db_path (str): Path to the SQLite database file.
            table_name (str): Name of the table to store state.
        """
        self.db_path = db_path
        self.table_name = table_name
        self._init_db()

    def _get_connection(self) -> sqlite3.Connection:
        """Get a connection to the SQLite database."""
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            return conn
        except sqlite3.Error as e:
            logger.error(f"Failed to connect to SQLite database: {e}")
            raise StateMemoryError(f"Database connection failed: {e}") from e

    def _init_db(self) -> None:
        """Initialize the database table if it doesn't exist."""
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(f'''
                    CREATE TABLE IF NOT EXISTS {self.table_name} (
                        key TEXT PRIMARY KEY,
                        value TEXT NOT NULL,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                conn.commit()
        except sqlite3.Error as e:
            logger.error(f"Failed to initialize database table: {e}")
            raise StateMemoryError(f"Database initialization failed: {e}") from e

    def set(self, key: str, value: Any) -> bool:
        """
        Store a value in the state memory.
        
        Args:
            key (str): The key to store the value under.
            value (Any): The value to store (must be JSON serializable).
            
        Returns:
            bool: True if successful.
        """
        if not key:
            raise StateMemoryError("Key cannot be empty")
            
        try:
            json_value = json.dumps(value)
        except TypeError as e:
            raise StateMemoryError(f"Value must be JSON serializable: {e}") from e
            
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(f'''
                    INSERT INTO {self.table_name} (key, value, updated_at)
                    VALUES (?, ?, CURRENT_TIMESTAMP)
                    ON CONFLICT(key) DO UPDATE SET 
                        value=excluded.value,
                        updated_at=CURRENT_TIMESTAMP
                ''', (key, json_value))
                conn.commit()
            return True
        except sqlite3.Error as e:
            logger.error(f"Failed to set value for key '{key}': {e}")
            raise StateMemoryError(f"Failed to set value: {e}") from e

    def get(self, key: str, default: Any = None) -> Any:
        """
        Retrieve a value from the state memory.
        
        Args:
            key (str): The key to retrieve.
            default (Any): Default value to return if key not found.
            
        Returns:
            Any: The stored value or default.
        """
        if not key:
            raise StateMemoryError("Key cannot be empty")
            
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(f'SELECT value FROM {self.table_name} WHERE key = ?', (key,))
                row = cursor.fetchone()
                
                if row is None:
                    return default
                    
                return json.loads(row['value'])
        except (sqlite3.Error, json.JSONDecodeError) as e:
            logger.error(f"Failed to get value for key '{key}': {e}")
            raise StateMemoryError(f"Failed to get value: {e}") from e

    def delete(self, key: str) -> bool:
        """
        Delete a value from the state memory.
        
        Args:
            key (str): The key to delete.
            
        Returns:
            bool: True if deleted successfully.
        """
        if not key:
            raise StateMemoryError("Key cannot be empty")
            
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(f'DELETE FROM {self.table_name} WHERE key = ?', (key,))
                conn.commit()
                return cursor.rowcount > 0
        except sqlite3.Error as e:
            logger.error(f"Failed to delete key '{key}': {e}")
            raise StateMemoryError(f"Failed to delete value: {e}") from e

    def clear(self) -> bool:
        """
        Clear all values from the state memory.
        
        Returns:
            bool: True if successful.
        """
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(f'DELETE FROM {self.table_name}')
                conn.commit()
            return True
        except sqlite3.Error as e:
            logger.error(f"Failed to clear state memory: {e}")
            raise StateMemoryError(f"Failed to clear state memory: {e}") from e
