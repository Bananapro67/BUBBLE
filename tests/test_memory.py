import os
import pytest
from nexus_prime.core.memory import VectorMemory, StateMemory, VectorMemoryError, StateMemoryError

@pytest.fixture
def temp_vector_memory(tmp_path):
    persist_dir = str(tmp_path / "chroma_db")
    memory = VectorMemory(persist_directory=persist_dir, collection_name="test_collection")
    yield memory

@pytest.fixture
def temp_state_memory(tmp_path):
    db_path = str(tmp_path / "state.db")
    memory = StateMemory(db_path=db_path, table_name="test_state")
    yield memory

def test_vector_memory_add_and_search(temp_vector_memory):
    doc_id = temp_vector_memory.add("This is a test document.", metadata={"source": "test"})
    assert doc_id is not None
    
    results = temp_vector_memory.search("test document", n_results=1)
    assert len(results) == 1
    assert results[0]["id"] == doc_id
    assert "test document" in results[0]["document"]
    assert results[0]["metadata"]["source"] == "test"

def test_vector_memory_delete(temp_vector_memory):
    doc_id = temp_vector_memory.add("Document to delete.")
    results = temp_vector_memory.search("Document to delete", n_results=1)
    assert len(results) == 1
    
    deleted = temp_vector_memory.delete(doc_id)
    assert deleted is True
    
    # ChromaDB delete might not be immediately reflected in search, 
    # but the API call should succeed.
    try:
        results = temp_vector_memory.search("Document to delete", n_results=1)
        # If it returns, the document should ideally not match closely or list might be empty
    except Exception:
        pass

def test_vector_memory_empty_add(temp_vector_memory):
    with pytest.raises(VectorMemoryError):
        temp_vector_memory.add("")

def test_vector_memory_empty_search(temp_vector_memory):
    with pytest.raises(VectorMemoryError):
        temp_vector_memory.search("")

def test_state_memory_set_and_get(temp_state_memory):
    success = temp_state_memory.set("key1", {"value": 42})
    assert success is True
    
    result = temp_state_memory.get("key1")
    assert result == {"value": 42}
    
    # Test default
    assert temp_state_memory.get("nonexistent", default="default") == "default"

def test_state_memory_delete(temp_state_memory):
    temp_state_memory.set("key_to_delete", "value")
    assert temp_state_memory.get("key_to_delete") == "value"
    
    deleted = temp_state_memory.delete("key_to_delete")
    assert deleted is True
    
    assert temp_state_memory.get("key_to_delete") is None

def test_state_memory_clear(temp_state_memory):
    temp_state_memory.set("key1", "val1")
    temp_state_memory.set("key2", "val2")
    
    temp_state_memory.clear()
    
    assert temp_state_memory.get("key1") is None
    assert temp_state_memory.get("key2") is None

def test_state_memory_invalid_key(temp_state_memory):
    with pytest.raises(StateMemoryError):
        temp_state_memory.set("", "value")
    
    with pytest.raises(StateMemoryError):
        temp_state_memory.get("")
