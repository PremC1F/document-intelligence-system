from langchain.text_splitter import RecursiveCharacterTextSplitter
from typing import List, Dict
from ..config import settings

def chunk_document(text: str, metadata: Dict) -> List[Dict]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
        length_function=len,
    )
    
    chunks = splitter.split_text(text)
    return [
        {
            "text": chunk,
            "metadata": {**metadata, "chunk_index": i}
        }
        for i, chunk in enumerate(chunks)
    ]
