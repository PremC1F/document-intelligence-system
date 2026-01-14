from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from langchain_openai import OpenAIEmbeddings
from typing import List, Dict
import uuid
from ..config import settings

class VectorStore:
    def __init__(self):
        self.client = QdrantClient(
            url=settings.qdrant_url,
            api_key=settings.qdrant_api_key
        )
        self.embeddings = OpenAIEmbeddings(
            model=settings.embedding_model,
            openai_api_key=settings.openai_api_key
        )
        self._ensure_collection()
    
    def _ensure_collection(self):
        collections = self.client.get_collections().collections
        if not any(c.name == settings.collection_name for c in collections):
            self.client.create_collection(
                collection_name=settings.collection_name,
                vectors_config=VectorParams(size=1536, distance=Distance.COSINE)
            )
    
    def add_documents(self, chunks: List[Dict]) -> List[str]:
        texts = [c["text"] for c in chunks]
        vectors = self.embeddings.embed_documents(texts)
        
        points = []
        ids = []
        for i, (chunk, vector) in enumerate(zip(chunks, vectors)):
            point_id = str(uuid.uuid4())
            ids.append(point_id)
            points.append(
                PointStruct(
                    id=point_id,
                    vector=vector,
                    payload={"text": chunk["text"], **chunk["metadata"]}
                )
            )
        
        self.client.upsert(collection_name=settings.collection_name, points=points)
        return ids
    
    def search(self, query: str, limit: int = 5) -> List[Dict]:
        query_vector = self.embeddings.embed_query(query)
        results = self.client.search(
            collection_name=settings.collection_name,
            query_vector=query_vector,
            limit=limit
        )
        return [{"text": r.payload["text"], "metadata": r.payload, "score": r.score} for r in results]
