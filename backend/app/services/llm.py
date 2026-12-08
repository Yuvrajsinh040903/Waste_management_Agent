from __future__ import annotations

from typing import List
from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
from langchain_core.messages import HumanMessage
from backend.app.core.config import settings
from backend.app.services.retriever import get_retriever


class GroqLLM:
    def __init__(self, model_name: str = "llama-3.1-70b-versatile"):
        if not settings.groq_api_key:
            raise ValueError("GROQ_API_KEY not set in environment")
        self.llm = ChatGroq(
            groq_api_key=settings.groq_api_key,
            model_name=model_name,
            temperature=0.1,
            max_tokens=1024,
        )
        self.prompt = PromptTemplate(
            input_variables=["context", "question"],
            template=(
                "You are a helpful AI assistant. Use the following context to answer the question accurately and concisely.\n\n"
                "Context:\n{context}\n\nQuestion: {question}\n\n"
                "Answer only from the context. If insufficient, say you cannot answer from the provided context."
            ),
        )

    def answer(self, question: str, context: str) -> str:
        content = self.prompt.format(context=context, question=question)
        response = self.llm.invoke([HumanMessage(content=content)])
        return response.content


_LLM: GroqLLM | None = None


def get_llm() -> GroqLLM:
    global _LLM
    if _LLM is None:
        _LLM = GroqLLM()
    return _LLM


def rag_answer(question: str, top_k: int = 5) -> dict:
    retriever = get_retriever()
    results = retriever.retrieve(question, top_k=top_k)
    context = "\n\n".join([r["content"] for r in results]) if results else ""
    if not context:
        return {"answer": "No relevant context found to answer the question.", "sources": []}
    llm = get_llm()
    answer = llm.answer(question, context)
    return {"answer": answer, "sources": results}


