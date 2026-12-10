
import os
import re
import chromadb

from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer

from app.ingestion.pipeline import (
    POLICY_DIR,
    EXPORT_DIR,
    chunk_documents
)
from app.ingestion.unified_loader import load_document
from app.ingestion.csv_loader import load_csv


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
# ROLE-BASED ACCESS CONTROL
# ==========================================

VALID_ROLES = {"employee", "hr"}


def get_allowed_roles(metadata):
    """Determine which roles can access a document."""

    file_name = str(
        metadata.get("file_name", "")
    ).lower()

    source_type = str(
        metadata.get("source_type", "")
    ).lower()

    if (
        source_type in {"csv", "xlsx", "excel"}
        or file_name.endswith((".csv", ".xlsx", ".xls"))
    ):
        return "employee,hr" if file_name == "hr_handbook.docx" else "hr"

    return "employee,hr"


def validate_role(role):
    """Reject unknown roles."""

    role = str(role).strip().lower()

    if role not in VALID_ROLES:
        raise ValueError(
            "Invalid role. Allowed roles: employee, hr"
        )

    return role


def can_access_document(metadata, role):
    """Check document access without case sensitivity."""

    role = validate_role(role)

    allowed_roles = metadata.get("allowed_roles")

    if not allowed_roles:
        allowed_roles = get_allowed_roles(metadata)

    allowed = {
        item.strip().lower()
        for item in str(allowed_roles).split(",")
    }

    return role in allowed


def filter_by_role(results, role):
    """Filter retrieval results using document permissions."""

    role = validate_role(role)

    return [
        result
        for result in results
        if can_access_document(
            result.get("metadata", {}),
            role
        )
    ]


# ==========================================
# DOCUMENT LOADING AND INDEXING
# ==========================================

def load_all_documents():
    """Load PDF, CSV, DOCX and XLSX documents."""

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

            elif extension in {".pdf", ".docx", ".xlsx", ".xls"}:
                documents.extend(load_document(path))

    return documents


def index_documents():
    """Create embeddings and store chunks with access metadata."""

    documents = load_all_documents()
    chunks = chunk_documents(documents)

    if not chunks:
        print("No documents found.")
        return

    ids = []
    texts = []
    metadatas = []

    for index, chunk in enumerate(chunks):

        source = chunk.get("source", "unknown")
        metadata = chunk.get("metadata", {})

        file_name = str(
            metadata.get(
                "file_name",
                os.path.basename(str(source))
            )
        )

        document_metadata = {
            "source": str(source),
            "source_type": str(
                metadata.get("source_type", "unknown")
            ),
            "file_name": file_name,
            "page_or_section": str(
                chunk.get("page_or_section", "unknown")
            ),
            "emp_id": str(metadata.get("emp_id", "")),
            "record_type": str(metadata.get("record_type", "")),
        }

        document_metadata["allowed_roles"] = get_allowed_roles(
            document_metadata
        )

        ids.append(f"{source}_{index}")
        texts.append(chunk["text"])
        metadatas.append(document_metadata)

    embeddings = embedding_model.encode(texts).tolist()

    collection.upsert(
        ids=ids,
        documents=texts,
        embeddings=embeddings,
        metadatas=metadatas
    )

    reset_bm25_index()

    print("\n========== RAG INDEXING SUMMARY ==========")
    print("Documents loaded:", len(documents))
    print("Chunks indexed:", len(chunks))
    print("ChromaDB collection:", COLLECTION_NAME)


# ==========================================
# EXISTING RAG RETRIEVAL
# ==========================================

def retrieve_documents(question, top_k=3, role="employee"):
    """Keyword + semantic retrieval with role filtering."""

    role = validate_role(role)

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
        n_results=min(20, collection.count())
    )

    candidates = {}

    for index, document in enumerate(
        semantic_results["documents"][0]
    ):

        metadata = semantic_results["metadatas"][0][index]

        if not can_access_document(metadata, role):
            continue

        distance = semantic_results["distances"][0][index]
        key = " ".join(document.lower().split())

        candidates[key] = {
            "text": document,
            "metadata": metadata,
            "distance": distance
        }

    all_documents = collection.get(
        include=["documents", "metadatas"]
    )

    for document, metadata in zip(
        all_documents["documents"],
        all_documents["metadatas"]
    ):

        if not can_access_document(metadata, role):
            continue

        document_words = set(document.lower().split())
        keyword_score = len(query_words & document_words)

        if keyword_score > 0:

            key = " ".join(document.lower().split())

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


def reset_bm25_index():
    """Clear the cached BM25 index."""

    global _bm25_index
    global _bm25_documents
    global _bm25_ids
    global _bm25_metadatas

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
    """Build BM25 index using all ChromaDB chunks."""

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


def bm25_search(query, k=3, role="employee"):
    """BM25 search with role-based filtering."""

    role = validate_role(role)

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

        metadata = _bm25_metadatas[index]

        if not can_access_document(metadata, role):
            continue

        normalized_text = " ".join(
            _bm25_documents[index].lower().split()
        )

        if normalized_text in seen_texts:
            continue

        seen_texts.add(normalized_text)

        results.append({
            "id": _bm25_ids[index],
            "text": _bm25_documents[index],
            "metadata": metadata,
            "score": float(scores[index])
        })

        if len(results) >= k:
            break

    return results


def vector_search(query, k=3, role="employee"):
    """Vector search with role-based filtering."""

    role = validate_role(role)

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

        metadata = search_results["metadatas"][0][index]

        if not can_access_document(metadata, role):
            continue

        normalized_text = " ".join(document.lower().split())

        if normalized_text in seen_texts:
            continue

        seen_texts.add(normalized_text)

        distance = search_results["distances"][0][index]

        results.append({
            "id": search_results["ids"][0][index],
            "text": document,
            "metadata": metadata,
            "distance": float(distance),
            "score": float(1 - distance)
        })

        if len(results) >= k:
            break

    return results


# ==========================================
# HYBRID SEARCH WITH RRF
# ==========================================

def hybrid_search(query, k=3, weight=0.5, role="employee"):
    """Combine BM25 and vector search using weighted RRF."""

    role = validate_role(role)

    if not 0.0 <= weight <= 1.0:
        raise ValueError("weight must be between 0.0 and 1.0")

    bm25_results = bm25_search(
        query,
        k=20,
        role=role
    )

    vector_results = vector_search(
        query,
        k=20,
        role=role
    )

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
# ROLE SECURITY TEST
# ==========================================

def test_role_access():
    """Check employee and HR access separately."""

    question = "employee leave balance salary employee records"

    employee_results = hybrid_search(
        question,
        k=10,
        role="employee"
    )

    hr_results = hybrid_search(
        question,
        k=10,
        role="hr"
    )

    employee_has_restricted = any(
        not can_access_document(
            result["metadata"],
            "employee"
        )
        for result in employee_results
    )

    hr_has_expected_access = all(
        can_access_document(
            result["metadata"],
            "hr"
        )
        for result in hr_results
    )

    print("\n========== ROLE ACCESS TEST ==========")

    print("Employee results:", len(employee_results))
    print("HR results:", len(hr_results))

    print(
        "Employee retrieved HR-only data:",
        employee_has_restricted
    )

    print(
        "Employee access:",
        "PASS" if not employee_has_restricted else "FAIL"
    )

    print(
        "HR access:",
        "PASS" if hr_has_expected_access else "FAIL"
    )

    print("\nEmployee-visible sources:")

    for result in employee_results:
        print("-", result["metadata"].get("file_name"))

    print("\nHR-visible sources:")

    for result in hr_results:
        print("-", result["metadata"].get("file_name"))

    try:
        hybrid_search(question, role="guest")
    except ValueError:
        print("\nInvalid role rejection: PASS")
    else:
        print("\nInvalid role rejection: FAIL")


# ==========================================
# TEST
# ==========================================

if __name__ == "__main__":

    print("Existing indexed chunks:", collection.count())

    question = "What is the employee leave policy?"

    print("\n========== EMPLOYEE RAG RETRIEVAL ==========")

    results = retrieve_documents(
        question,
        role="employee"
    )

    for result in results:
        print("\nSource:", result["metadata"]["file_name"])
        print("Page:", result["metadata"]["page_or_section"])
        print("Content:", result["text"][:300])
        print("Distance:", round(result["distance"], 4))
        print("Keyword score:", result["keyword_score"])
        print("Combined score:", round(result["combined_score"], 4))

    print("\n========== BM25 SEARCH ==========")

    for result in bm25_search(question, k=3, role="employee"):
        print("\nSource:", result["metadata"]["file_name"])
        print("Score:", round(result["score"], 4))
        print("Content:", result["text"][:200])

    print("\n========== VECTOR SEARCH ==========")

    for result in vector_search(question, k=3, role="employee"):
        print("\nSource:", result["metadata"]["file_name"])
        print("Distance:", round(result["distance"], 4))
        print("Content:", result["text"][:200])

    print("\n========== HYBRID SEARCH ==========")

    for result in hybrid_search(
        question,
        k=3,
        role="employee"
    ):
        print("\nSource:", result["metadata"]["file_name"])
        print("RRF Score:", round(result["rrf_score"], 6))
        print("Content:", result["text"][:200])

    test_role_access()
