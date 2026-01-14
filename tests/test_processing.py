import pytest
from src.processing.chunker import chunk_document

def test_chunk_document():
    text = "This is a test document. " * 100
    metadata = {"filename": "test.pdf"}
    chunks = chunk_document(text, metadata)
    
    assert len(chunks) > 0
    assert all("text" in chunk for chunk in chunks)
    assert all("metadata" in chunk for chunk in chunks)
