from langgraph.graph import StateGraph, END
from typing import TypedDict, List
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from ..storage.vector_store import VectorStore
from ..config import settings

class QueryState(TypedDict):
    question: str
    context: List[dict]
    answer: str

def retrieve_context(state: QueryState) -> QueryState:
    vector_store = VectorStore()
    results = vector_store.search(state["question"], limit=5)
    state["context"] = results
    return state

def generate_answer(state: QueryState) -> QueryState:
    llm = ChatOpenAI(model=settings.llm_model, temperature=0)
    
    context_text = "\n\n".join([
        f"Source {i+1}: {doc['text']}"
        for i, doc in enumerate(state["context"])
    ])
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", "Answer the question based only on the provided context. Include source numbers in your answer."),
        ("human", "Context:\n{context}\n\nQuestion: {question}")
    ])
    
    chain = prompt | llm
    response = chain.invoke({
        "context": context_text,
        "question": state["question"]
    })
    
    state["answer"] = response.content
    return state

def create_query_agent():
    workflow = StateGraph(QueryState)
    workflow.add_node("retrieve", retrieve_context)
    workflow.add_node("generate", generate_answer)
    workflow.set_entry_point("retrieve")
    workflow.add_edge("retrieve", "generate")
    workflow.add_edge("generate", END)
    return workflow.compile()

def query_documents(question: str) -> dict:
    agent = create_query_agent()
    result = agent.invoke({"question": question, "context": [], "answer": ""})
    return {
        "answer": result["answer"],
        "sources": result["context"]
    }
