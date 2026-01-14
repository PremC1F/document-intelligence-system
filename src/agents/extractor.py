from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field
from typing import List, Optional
from ..config import settings

class Invoice(BaseModel):
    invoice_number: str
    date: str
    vendor: str
    total_amount: float
    line_items: List[str]

class Contract(BaseModel):
    parties: List[str]
    effective_date: str
    termination_date: Optional[str]
    key_terms: List[str]

class Resume(BaseModel):
    name: str
    email: str
    phone: Optional[str]
    skills: List[str]
    experience: List[str]
    education: List[str]

def extract_structured_data(text: str, doc_type: str) -> dict:
    llm = ChatOpenAI(model=settings.llm_model, temperature=0)
    
    schema_map = {
        "invoice": Invoice,
        "contract": Contract,
        "resume": Resume
    }
    
    schema = schema_map.get(doc_type.lower())
    if not schema:
        raise ValueError(f"Unknown document type: {doc_type}")
    
    structured_llm = llm.with_structured_output(schema)
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", f"Extract structured information from this {doc_type}. Be accurate and thorough."),
        ("human", "{text}")
    ])
    
    chain = prompt | structured_llm
    result = chain.invoke({"text": text})
    return result.dict()
