from rag.reranker import rerank


def test_matching_chunk_ranks_first():
    results = [
        {"content": "office parking rules", "source": "a", "score": 0.3},
        {"content": "annual leave policy details", "source": "b", "score": 0.3},
    ]
    assert rerank("leave policy", results)[0]["source"] == "b"


def test_empty_results():
    assert rerank("anything", []) == []
