
import os
import hashlib
from datetime import datetime, timezone

from app.ingestion.unified_loader import load_document
from app.ingestion.index_registry import (
    needs_reindex,
    get_file_record,
    register_file
)


POLICY_DIR = "data/policies"
EXPORT_DIR = "data/exports"

# Four verified assessment sources.
ASSESSMENT_FILES = [
    "data/policies/day1_policy.pdf",
    "data/policies/scanned_policy.pdf",
    "data/exports/hr_handbook.docx",
    "data/exports/hr_enterprise_data.xlsx"
]


def chunk_documents(documents, chunk_size=1000, overlap=150):
    """Split extracted documents into overlapping chunks."""

    chunks = []

    for document in documents:
        text = document.get("text", "").strip()

        if not text:
            continue

        start = 0

        while start < len(text):
            end = start + chunk_size
            chunk_text = text[start:end].strip()

            if chunk_text:
                chunks.append({
                    **document,
                    "text": chunk_text
                })

            start += chunk_size - overlap

    return chunks


def get_roles(path):
    """Assign access roles to each source."""

    filename = os.path.basename(path).lower()

    if filename == "hr_enterprise_data.xlsx":
        return ["HR"]

    return ["Employee", "HR"]


def make_chunk_id(path, file_hash_value, index):
    """Create stable IDs that change when the source file changes."""

    path_key = os.path.normpath(path).replace("\\", "/")
    path_hash = hashlib.sha256(path_key.encode()).hexdigest()[:12]

    return f"{path_hash}_{file_hash_value[:12]}_{index}"


def ingest_file(path):
    """Extract, chunk, embed and store one file."""

    if not needs_reindex(path):
        return {
            "file": path,
            "status": "skipped",
            "chunks": 0
        }

    # Import here to avoid a circular import at module startup.
    from app.rag.retriever import collection, embedding_model
    from app.ingestion.file_hash import file_hash

    documents = load_document(path)

    if not documents:
        raise ValueError("No documents extracted from file.")

    chunks = chunk_documents(documents)

    if not chunks:
        raise ValueError("No text chunks created.")

    current_hash = file_hash(path)
    roles = get_roles(path)
    now = datetime.now(timezone.utc).isoformat()

    ids = []
    texts = []
    metadatas = []

    for index, chunk in enumerate(chunks):
        metadata = chunk.get("metadata", {})

        chunk_id = make_chunk_id(path, current_hash, index)

        ids.append(chunk_id)
        texts.append(chunk["text"])

        metadatas.append({
            "source": path,
            "source_type": str(metadata.get("source_type", os.path.splitext(path)[1].lower().lstrip("."))),
            "file_name": os.path.basename(path),
            "page_or_section": str(chunk.get("page_or_section", "unknown")),
            "allowed_roles": ",".join(roles),
            "created_date": now,
            "last_synced_at": now,
            "extraction_method": str(metadata.get("extraction_method", "normal")),
            "emp_id": str(metadata.get("emp_id", "")),
            "record_type": str(metadata.get("record_type", ""))
        })

    # Generate embeddings before modifying the existing index.
    embeddings = embedding_model.encode(
        texts,
        show_progress_bar=True
    ).tolist()

    # Store new chunks first.
    collection.upsert(
        ids=ids,
        documents=texts,
        embeddings=embeddings,
        metadatas=metadatas
    )

    # Delete old chunks only after the new chunks were stored.
    previous = get_file_record(path) or {}
    old_ids = previous.get("chunk_ids", [])

    if old_ids:
        collection.delete(ids=old_ids)

    register_file(
        path,
        len(chunks),
        chunk_ids=ids,
        allowed_roles=roles
    )

    return {
        "file": path,
        "status": "processed",
        "chunks": len(chunks)
    }


def run_ingestion():
    """Run incremental ingestion on the four assessment files."""

    summary = []

    print("\n========== ENTERPRISE INGESTION ==========")

    for path in ASSESSMENT_FILES:
        if not os.path.isfile(path):
            summary.append({
                "file": path,
                "status": "failed",
                "error": "File not found"
            })
            continue

        try:
            result = ingest_file(path)
            summary.append(result)

        except Exception as error:
            summary.append({
                "file": path,
                "status": "failed",
                "error": str(error)
            })

    print("\n========== INGESTION SUMMARY ==========")

    for item in summary:
        print("\nFile:", item["file"])
        print("Status:", item["status"])

        if item["status"] == "failed":
            print("Error:", item["error"])
        else:
            print("Chunks:", item["chunks"])

    print("\n========== TOTALS ==========")
    print("Files discovered:", len(summary))
    print("Files processed:", sum(x["status"] == "processed" for x in summary))
    print("Files skipped:", sum(x["status"] == "skipped" for x in summary))
    print("Files failed:", sum(x["status"] == "failed" for x in summary))
    print("Total new chunks:", sum(
        x.get("chunks", 0)
        for x in summary
        if x["status"] == "processed"
    ))

    from app.rag.retriever import collection
    print("Total chunks in ChromaDB:", collection.count())

    return summary


if __name__ == "__main__":
    run_ingestion()
