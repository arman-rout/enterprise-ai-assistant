from rag.embeddings import tokenize


def rerank(query: str, results: list[dict], top_k: int = 3) -> list[dict]:
    """Blend vector score with the share of query words found in the chunk."""
    words = set(tokenize(query))
    ranked = []
    for item in results:
        overlap = len(words & set(tokenize(item["content"]))) / len(words) if words else 0.0
        ranked.append({**item, "rerank_score": round(0.5 * item["score"] + 0.5 * overlap, 4)})
    return sorted(ranked, key=lambda r: r["rerank_score"], reverse=True)[:top_k]
