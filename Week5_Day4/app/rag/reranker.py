
from sentence_transformers import CrossEncoder
from app.config import load_config


# Load model name from config.yaml
settings = load_config()

RERANKER_MODEL = settings.get(
    "reranker", {}
).get(
    "model",
    "cross-encoder/ms-marco-MiniLM-L-6-v2"
)

# Load the model once when this module is imported
cross_encoder = CrossEncoder(RERANKER_MODEL)


def rerank_documents(query, documents, top_k=5):
    """
    Rerank retrieved documents using a Cross-Encoder.
    """

    if not documents:
        return []

    pairs = [
        (query, document["text"])
        for document in documents
    ]

    scores = cross_encoder.predict(pairs)

    reranked_documents = []

    for document, score in zip(documents, scores):
        result = document.copy()
        result["rerank_score"] = float(score)
        reranked_documents.append(result)

    reranked_documents.sort(
        key=lambda item: item["rerank_score"],
        reverse=True
    )

    return reranked_documents[:top_k]


if __name__ == "__main__":
    print("Cross-Encoder model loaded successfully.")
    print("Model:", RERANKER_MODEL)
