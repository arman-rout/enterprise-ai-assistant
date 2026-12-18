"""Gathers findings from several internal documents (no web access)."""
from sqlalchemy.orm import Session

from database.models import User
from rag.reranker import rerank
from rag.retriever import retrieve
from services import llm_service


def run(db: Session, user: User, message: str) -> dict:
    hits = rerank(message, retrieve(db, message, user.role, top_k=20), top_k=6)
    if not hits:
        return {"answer": "No relevant material found to research this.", "sources": []}
    findings = "\n".join(f"- [{h['source']}] {h['content'][:300]}" for h in hits)
    answer = llm_service.generate(f"Summarise the findings for: {message}", findings)
    return {"answer": answer or f"Findings:\n{findings}", "sources": sorted({h["source"] for h in hits})}
