
import os
import re
import chromadb

from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer

from app.config import load_config

from app.ingestion.pipeline import (
    POLICY_DIR,
    EXPORT_DIR,
    chunk_documents
)

from app.ingestion.unified_loader import load_document
from app.ingestion.csv_loader import load_csv


# ==========================================
# CONFIGURATION AND DATABASE
# ==========================================

CHROMA_PATH = "./chroma_db_enterprise"
COLLECTION_NAME = "enterprise_documents"
EMBEDDING_MODEL = "all-MiniLM-L6-v2"

client = chromadb.PersistentClient(path=CHROMA_PATH)

collection = client.get_or_create_collection(
    name=COLLECTION_NAME,
    metadata={"hnsw:space": "cosine"}
)

embedding_model = SentenceTransformer(EMBEDDING_MODEL)


# ==========================================
# DOCUMENT LOADING AND INDEXING
# ==========================================

def load_all_documents():
    """Load all PDF policies and CSV exports."""

    documents = []

    for folder in [POLICY_DIR, EXPORT_DIR]:

        if not os.path.isdir(folder):
            continue

        for filename in sorted(os.listdir(folder)):

            path = os.path.join(folder, filename)

            if not os.path.isfile(path):
                continue

            extension = os.path.splitext(path)[1].lower()

            if extension == ".csv":
                documents.extend(load_csv(path))

            elif extension == ".pdf":
                documents.extend(load_document(path))

    return documents


def index_documents():
    """Index documents using chunk settings from YAML."""

    config = load_config()
    retrieval_config = config["retrieval"]

    documents = load_all_documents()

    chunk_size = retrieval_config["chunk_size"]
    chunk_overlap = retrieval_config["chunk_overlap"]

    chunks = chunk_documents(
        documents,
        chunk_size=chunk_size,
        overlap=chunk_overlap
    )

    if not chunks:
        print("No documents found.")
        return

    ids = []
    texts = []
    metadatas = []

    for index, chunk in enumerate(chunks):

        source = chunk.get("source", "unknown")
        metadata = chunk.get("metadata", {})

        ids.append(f"{source}_{index}")
        texts.append(chunk["text"])

        metadatas.append({
            "source": str(source),
            "source_type": str(metadata.get("source_type", "unknown")),
            "file_name": str(metadata.get("file_name", "unknown")),
            "page_or_section": str(
                chunk.get("page_or_section", "unknown")
            ),
            "emp_id": str(metadata.get("emp_id", "")),
            "record_type": str(metadata.get("record_type", ""))
        })

    embeddings = embedding_model.encode(texts).tolist()

    collection.upsert(
        ids=ids,
        documents=texts,
        embeddings=embeddings,
        metadatas=metadatas
    )

    print("\n========== RAG INDEXING SUMMARY ==========")
    print("Documents loaded:", len(documents))
    print("Chunks indexed:", len(chunks))
    print("Chunk size:", chunk_size)
    print("Chunk overlap:", chunk_overlap)
    print("ChromaDB collection:", COLLECTION_NAME)


# ==========================================
# EXISTING RAG RETRIEVAL
# ==========================================

def retrieve_documents(question, top_k=3):
    """Existing keyword + semantic retrieval."""

    if collection.count() == 0:
        return []

    stop_words = {
        "what", "is", "the", "a", "an", "of",
        "for", "to", "in", "and", "are", "how",
        "does", "do", "about", "explain"
    }

    query_words = {
        word.lower().strip(".,?!")
        for word in question.split()
        if word.lower().strip(".,?!") not in stop_words
    }

    query_embedding = embedding_model.encode(
        [question]
    ).tolist()

    semantic_results = collection.query(
        query_embeddings=query_embedding,
        n_results=min(20, collection.count()),
        where={"source_type": "pdf"}
    )

    candidates = {}

    for index, document in enumerate(
        semantic_results["documents"][0]
    ):

        metadata = semantic_results["metadatas"][0][index]
        distance = semantic_results["distances"][0][index]

        key = " ".join(document.lower().split())

        candidates[key] = {
            "text": document,
            "metadata": metadata,
            "distance": distance
        }

    all_documents = collection.get(
        where={"source_type": "pdf"},
        include=["documents", "metadatas"]
    )

    for document, metadata in zip(
        all_documents["documents"],
        all_documents["metadatas"]
    ):

        document_lower = document.lower()
        document_words = set(document_lower.split())

        keyword_score = len(query_words & document_words)

        if keyword_score > 0:

            key = " ".join(document_lower.split())

            if key not in candidates:
                candidates[key] = {
                    "text": document,
                    "metadata": metadata,
                    "distance": 1.0
                }

    retrieved = []

    for item in candidates.values():

        document_words = set(item["text"].lower().split())

        keyword_score = len(query_words & document_words)
        semantic_score = 1 - item["distance"]

        item["keyword_score"] = keyword_score

        item["combined_score"] = (
            keyword_score * 0.7
            + semantic_score * 0.3
        )

        retrieved.append(item)

    retrieved.sort(
        key=lambda item: item["combined_score"],
        reverse=True
    )

    unique_results = []
    seen_texts = set()

    for item in retrieved:

        normalized_text = " ".join(
            item["text"].lower().split()
        )

        if normalized_text in seen_texts:
            continue

        seen_texts.add(normalized_text)
        unique_results.append(item)

    return unique_results[:top_k]


# ==========================================
# BM25 AND VECTOR SEARCH
# ==========================================

_bm25_index = None
_bm25_documents = []
_bm25_ids = []
_bm25_metadatas = []


def tokenize(text):
    """Preserve exact codes such as HR-204."""

    return re.findall(
        r"[a-zA-Z0-9]+(?:-[a-zA-Z0-9]+)*",
        text.lower()
    )


def build_bm25_index():
    """Build BM25 index using ChromaDB chunks."""

    global _bm25_index
    global _bm25_documents
    global _bm25_ids
    global _bm25_metadatas

    if _bm25_index is not None:
        return

    data = collection.get(
        include=["documents", "metadatas"]
    )

    _bm25_ids = data["ids"]
    _bm25_documents = data["documents"]
    _bm25_metadatas = data["metadatas"]

    if not _bm25_documents:
        print("No documents available for BM25.")
        return

    tokenized_corpus = [
        tokenize(document)
        for document in _bm25_documents
    ]

    _bm25_index = BM25Okapi(tokenized_corpus)

    print("BM25 index created successfully.")
    print("Total BM25 chunks:", len(_bm25_documents))


def bm25_search(query, k=3):
    """Retrieve unique top-k chunks using BM25."""

    build_bm25_index()

    if _bm25_index is None:
        return []

    query_tokens = tokenize(query)
    scores = _bm25_index.get_scores(query_tokens)

    ranked_indices = sorted(
        range(len(scores)),
        key=lambda index: scores[index],
        reverse=True
    )

    results = []
    seen_texts = set()

    for index in ranked_indices:

        normalized_text = " ".join(
            _bm25_documents[index].lower().split()
        )

        if normalized_text in seen_texts:
            continue

        seen_texts.add(normalized_text)

        results.append({
            "id": _bm25_ids[index],
            "text": _bm25_documents[index],
            "metadata": _bm25_metadatas[index],
            "score": float(scores[index])
        })

        if len(results) >= k:
            break

    return results


def vector_search(query, k=3):
    """Retrieve unique top-k chunks using vector similarity."""

    total_chunks = collection.count()

    if total_chunks == 0:
        return []

    query_embedding = embedding_model.encode(
        [query]
    ).tolist()

    search_results = collection.query(
        query_embeddings=query_embedding,
        n_results=total_chunks,
        include=[
            "documents",
            "metadatas",
            "distances"
        ]
    )

    results = []
    seen_texts = set()

    for index, document in enumerate(
        search_results["documents"][0]
    ):

        normalized_text = " ".join(document.lower().split())

        if normalized_text in seen_texts:
            continue

        seen_texts.add(normalized_text)

        distance = search_results["distances"][0][index]

        results.append({
            "id": search_results["ids"][0][index],
            "text": document,
            "metadata": search_results["metadatas"][0][index],
            "distance": float(distance),
            "score": float(1 - distance)
        })

        if len(results) >= k:
            break

    return results


# ==========================================
# HYBRID SEARCH WITH RRF
# ==========================================

def hybrid_search(query, k=3, weight=0.5, candidate_k=20):
    """Combine BM25 and vector search using weighted RRF."""

    if not 0.0 <= weight <= 1.0:
        raise ValueError("weight must be between 0.0 and 1.0")

    bm25_results = bm25_search(query, k=candidate_k)
    vector_results = vector_search(query, k=candidate_k)

    scores = {}
    documents = {}

    for rank, result in enumerate(bm25_results, start=1):

        doc_id = result["id"]

        scores[doc_id] = scores.get(doc_id, 0.0) + (
            weight / (60 + rank)
        )

        documents[doc_id] = result.copy()

    for rank, result in enumerate(vector_results, start=1):

        doc_id = result["id"]

        scores[doc_id] = scores.get(doc_id, 0.0) + (
            (1 - weight) / (60 + rank)
        )

        documents[doc_id] = result.copy()

    ranked_results = sorted(
        documents.values(),
        key=lambda result: scores[result["id"]],
        reverse=True
    )

    final_results = []
    seen_texts = set()

    for result in ranked_results:

        normalized_text = " ".join(
            result["text"].lower().split()
        )

        if normalized_text in seen_texts:
            continue

        seen_texts.add(normalized_text)

        result["rrf_score"] = scores[result["id"]]
        final_results.append(result)

        if len(final_results) >= k:
            break

    return final_results


# ==========================================
# CONFIGURABLE RETRIEVAL PIPELINE
# ==========================================

def configured_search(query, use_reranker_override=None):
    """
    Retrieve documents using YAML settings.

    Supports:
    - BM25 only
    - Vector only
    - Hybrid BM25 + Vector
    - Optional Cross-Encoder reranking

    The optional override is used for ON/OFF evaluation.
    Normal application calls continue using config.yaml.
    """

    config = load_config()
    settings = config["retrieval"]

    use_bm25 = settings["use_bm25"]
    use_vector = settings["use_vector"]
    use_reranker = settings["use_reranker"]

    # Override reranker setting only when explicitly provided.
    if use_reranker_override is not None:
        use_reranker = use_reranker_override

    top_k = settings["top_k"]
    candidate_k = settings["candidate_k"]
    weight = settings["hybrid_weight"]

    if collection.count() == 0:
        print("ChromaDB is empty. Run index_documents() first.")
        return []

    # Select retrieval method.
    if use_bm25 and use_vector:

        results = hybrid_search(
            query,
            k=candidate_k,
            weight=weight,
            candidate_k=candidate_k
        )

        retrieval_method = "Hybrid BM25 + Vector"

    elif use_bm25:

        results = bm25_search(
            query,
            k=candidate_k
        )

        retrieval_method = "BM25"

    elif use_vector:

        results = vector_search(
            query,
            k=candidate_k
        )

        retrieval_method = "Vector"

    else:
        raise ValueError(
            "Enable at least one retrieval method in config.yaml."
        )

    # Apply optional Cross-Encoder reranking.
    if use_reranker:

        from app.rag.reranker import rerank_documents

        results = rerank_documents(
            query,
            results,
            top_k=top_k
        )

        retrieval_method += " + Cross-Encoder"

    else:

        results = results[:top_k]

    print("\n========== CONFIGURED RETRIEVAL ==========")
    print("Retrieval method:", retrieval_method)
    print("BM25 enabled:", use_bm25)
    print("Vector enabled:", use_vector)
    print("Reranker enabled:", use_reranker)
    print("Candidate count:", candidate_k)
    print("Final result count:", len(results))

    return results


# ==========================================
# TEST
# ==========================================

if __name__ == "__main__":

    print("Existing indexed chunks:", collection.count())

    question = "What is the employee leave policy?"

    print("\n========== CONFIGURED SEARCH ==========")

    results = configured_search(question)

    for index, result in enumerate(results, start=1):

        print("\nRank:", index)
        print("Source:", result["metadata"]["file_name"])
        print("Content:", result["text"][:300])

        if "rerank_score" in result:
            print("Rerank score:", round(result["rerank_score"], 4))

        if "rrf_score" in result:
            print("RRF score:", round(result["rrf_score"], 6))
