from sqlalchemy.orm import Session

from database.models import User
from rag.reranker import rerank
from rag.retriever import retrieve
from services import llm_service

NOT_FOUND = "I could not find this in the documents you have access to."


def run(db: Session, user: User, message: str) -> dict:
    hits = rerank(message, retrieve(db, message, user.role))
    if not hits:
        return {"answer": NOT_FOUND, "sources": []}
    context = "\n\n".join(h["content"] for h in hits)
    answer = llm_service.generate(message, context) or hits[0]["content"]
    return {"answer": answer, "sources": sorted({h["source"] for h in hits})}
