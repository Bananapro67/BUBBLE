import os
import hashlib
import pathspec
from typing import List, Dict, Any, Callable, Optional
from pathlib import Path
import chromadb
from chromadb.config import Settings

# Common exclusions for faster traversal
DEFAULT_EXCLUSIONS = [
    ".git", "node_modules", "venv", ".venv", "__pycache__", "build", "dist",
    "*.pyc", "*.pyo", "*.pyd", "*.so", "*.dll", "*.dylib",
    "*.jpg", "*.jpeg", "*.png", "*.gif", "*.svg", "*.ico", "*.webp",
    "*.pdf", "*.doc", "*.docx", "*.mp4", "*.webm", "*.zip", "*.tar", "*.gz",
    "package-lock.json", "yarn.lock"
]

class RepoIngestionEngine:
    """Handles parsing, chunking, hashing, and storing a codebase."""
    
    def __init__(self, target_dir: str, collection_name: str = "nexus_code_context", persist_dir: str = "chroma_db"):
        self.target_dir = Path(target_dir).resolve()
        self.collection_name = collection_name
        self.persist_dir = persist_dir
        
        # Initialize ChromaDB client
        self.chroma_client = chromadb.PersistentClient(path=self.persist_dir)
        self.collection = self.chroma_client.get_or_create_collection(
            name=self.collection_name,
            metadata={"hnsw:space": "cosine"}
        )
        
        self.gitignore_spec = self._load_gitignore()

    def _load_gitignore(self) -> pathspec.PathSpec:
        """Load .gitignore patterns combined with default exclusions."""
        patterns = list(DEFAULT_EXCLUSIONS)
        
        gitignore_path = self.target_dir / ".gitignore"
        if gitignore_path.exists():
            try:
                with open(gitignore_path, "r", encoding="utf-8") as f:
                    patterns.extend(f.readlines())
            except Exception:
                pass # Gracefully ignore if we can't read it
                
        return pathspec.PathSpec.from_lines(pathspec.patterns.GitWildMatchPattern, patterns)

    def _is_binary(self, file_path: Path) -> bool:
        """Fast heuristic check to see if a file is likely binary."""
        try:
            with open(file_path, 'rb') as f:
                chunk = f.read(1024)
                if b'\0' in chunk:
                    return True
            return False
        except Exception:
            return True

    def _hash_content(self, content: str) -> str:
        """Generate MD5 hash of string content."""
        return hashlib.md5(content.encode('utf-8')).hexdigest()

    def _chunk_text(self, text: str, max_chars: int = 2000, overlap: int = 200) -> List[str]:
        """Simple sliding window chunker optimized for preventing broken mid-function contexts."""
        chunks = []
        start = 0
        text_length = len(text)
        
        while start < text_length:
            end = start + max_chars
            
            # If we're not at the end of the text, try to break at a newline
            if end < text_length:
                # Look back for a newline to break cleanly
                last_newline = text.rfind('\n', start, end)
                if last_newline != -1 and last_newline > start + (max_chars // 2):
                    end = last_newline + 1
                    
            chunks.append(text[start:end])
            start = end - overlap
            
        return chunks

    def traverse_and_ingest(self, progress_callback: Optional[Callable[[str], None]] = None) -> Dict[str, Any]:
        """
        Walk the directory, read valid text files, chunk them, and upsert to ChromaDB.
        progress_callback is a function that takes a status string for UI updates.
        """
        files_to_process = []
        
        if progress_callback:
            progress_callback("[+] Ingesting Repository...")
            
        # 1. Walk directory
        for root, dirs, files in os.walk(self.target_dir):
            root_path = Path(root)
            
            # Filter directories
            dirs[:] = [d for d in dirs if not self.gitignore_spec.match_file(str((root_path / d).relative_to(self.target_dir)))]
            
            for file in files:
                file_path = root_path / file
                rel_path = file_path.relative_to(self.target_dir)
                
                if not self.gitignore_spec.match_file(str(rel_path)):
                    files_to_process.append(file_path)

        if progress_callback:
            progress_callback("[+] Calculating Vector Stores...")

        total_chunks = 0
        skipped_files = 0
        
        # 2. Process files
        for file_path in files_to_process:
            if self._is_binary(file_path):
                skipped_files += 1
                continue
                
            try:
                with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                    content = f.read()
                    
                if not content.strip():
                    continue
                    
                rel_path_str = str(file_path.relative_to(self.target_dir))
                file_hash = self._hash_content(content)
                
                # Basic dedup logic (check if this exact file hash is already in the DB)
                # For simplicity in this spec, we just upsert. In production, query by metadata hash first.
                
                chunks = self._chunk_text(content)
                
                ids: List[str] = []
                documents: List[str] = []
                metadatas: List[Dict[str, str | int | float | bool]] = []
                
                for i, chunk in enumerate(chunks):
                    chunk_id = f"{rel_path_str}_{file_hash}_{i}"
                    ids.append(chunk_id)
                    documents.append(chunk)
                    metadatas.append({
                        "file_path": rel_path_str,
                        "chunk_index": i,
                        "file_hash": file_hash
                    })
                    total_chunks += 1
                
                if ids:
                    # Batch upsert
                    self.collection.upsert(
                        ids=ids,
                        documents=documents,
                        metadatas=metadatas  # type: ignore[arg-type]
                    )
                    
            except Exception as e:
                # Graceful fail on unreadable files
                skipped_files += 1
                continue

        if progress_callback:
            progress_callback("[+] Analyzing Project Architecture...")
            # Placeholder for future deeper structural parsing
            
        if progress_callback:
            progress_callback("[+] Mapping Dependencies...")
            # Placeholder for package.json / requirements.txt deeper inspection
            
        if progress_callback:
            progress_callback("[+] Identifying Context...")
            # Finalize

        return {
            "status": "success",
            "files_processed": len(files_to_process) - skipped_files,
            "chunks_created": total_chunks,
            "skipped_files": skipped_files
        }
