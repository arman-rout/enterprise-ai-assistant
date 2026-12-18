import json

from sqlalchemy.orm import Session

from database.models import Chunk, Document
from rag.embeddings import cosine, embed
from security.permissions import allowed_levels


def retrieve(db: Session, query: str, role: str, top_k: int = 10) -> list[dict]:
    """Permission filtering happens in the query, before any ranking."""
    rows = (
        db.query(Chunk, Document)
        .join(Document, Chunk.document_id == Document.id)
        .filter(Document.access_level.in_(allowed_levels(role)))
        .all()
    )
    query_vector = embed(query)
    results = [
        {"content": c.content, "source": d.filename, "score": cosine(query_vector, json.loads(c.embedding))}
        for c, d in rows
    ]
    results = [r for r in results if r["score"] > 0.05]
    return sorted(results, key=lambda r: r["score"], reverse=True)[:top_k]
