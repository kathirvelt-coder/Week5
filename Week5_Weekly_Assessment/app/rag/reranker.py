
from sentence_transformers import CrossEncoder

RERANKER_MODEL = "cross-encoder/ms-marco-MiniLM-L-6-v2"

# Load the reranking model once
reranker = CrossEncoder(RERANKER_MODEL)


def rerank_documents(query, documents, top_k=5):
    """
    Rerank retrieved documents using CrossEncoder.
    Input: top 20 hybrid-search results.
    Output: best top 5 results.
    """

    if not documents:
        return []

    candidates = documents[:20]

    pairs = [
        (query, document["text"])
        for document in candidates
    ]

    scores = reranker.predict(pairs)

    ranked = []

    for document, score in zip(candidates, scores):
        result = document.copy()
        result["rerank_score"] = float(score)
        ranked.append(result)

    ranked.sort(
        key=lambda item: item["rerank_score"],
        reverse=True
    )

    return ranked[:top_k]


if __name__ == "__main__":
    from app.rag.retriever import hybrid_search

    question = "What is the employee leave policy?"

    candidates = hybrid_search(question, k=20)

    results = rerank_documents(
        question,
        candidates,
        top_k=5
    )

    print("\n========== HYBRID + RERANKING ==========")

    for index, result in enumerate(results, start=1):
        print(f"\nRank: {index}")
        print("Source:", result["metadata"].get("file_name"))
        print("Rerank score:", round(result["rerank_score"], 4))
        print("Content:", result["text"][:200])
