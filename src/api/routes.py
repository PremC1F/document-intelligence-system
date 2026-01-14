from fastapi import APIRouter, UploadFile, File, HTTPException
from pydantic import BaseModel
from typing import List
import tempfile
import os
from ..processing.ocr import extract_text_from_pdf, extract_text_from_image
from ..processing.chunker import chunk_document
from ..storage.vector_store import VectorStore
from ..agents.extractor import extract_structured_data
from ..agents.query_agent import query_documents

router = APIRouter()
vector_store = VectorStore()

class QueryRequest(BaseModel):
    question: str

class QueryResponse(BaseModel):
    answer: str
    sources: List[dict]

@router.post("/upload")
async def upload_document(file: UploadFile = File(...), doc_type: str = "general"):
    if not file.filename.endswith(('.pdf', '.png', '.jpg', '.jpeg')):
        raise HTTPException(status_code=400, detail="Unsupported file type")
    
    with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(file.filename)[1]) as tmp:
        content = await file.read()
        tmp.write(content)
        tmp_path = tmp.name
    
    try:
        if file.filename.endswith('.pdf'):
            text = extract_text_from_pdf(tmp_path)
        else:
            text = extract_text_from_image(tmp_path)
        
        if not text.strip():
            raise HTTPException(status_code=400, detail="No text extracted from document")
        
        chunks = chunk_document(text, {"filename": file.filename, "doc_type": doc_type})
        doc_ids = vector_store.add_documents(chunks)
        
        extraction = None
        if doc_type in ["invoice", "contract", "resume"]:
            try:
                extraction = extract_structured_data(text, doc_type)
            except Exception as e:
                extraction = {"error": str(e)}
        
        return {
            "message": "Document processed successfully",
            "filename": file.filename,
            "chunks_created": len(chunks),
            "doc_ids": doc_ids[:3],
            "extraction": extraction
        }
    finally:
        os.unlink(tmp_path)

@router.post("/query", response_model=QueryResponse)
async def query(request: QueryRequest):
    result = query_documents(request.question)
    return QueryResponse(**result)

@router.get("/health")
async def health():
    return {"status": "healthy"}
