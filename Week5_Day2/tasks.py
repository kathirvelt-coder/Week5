
import os
from datetime import datetime, timezone
from uuid import uuid4

from sentence_transformers import SentenceTransformer
import chromadb

from celery_app import celery_app
from unified_loader import load_document


CHUNK_SIZE = 500
CHUNK_OVERLAP = 50

MODEL_NAME = "all-MiniLM-L6-v2"
CHROMA_PATH = "output/chroma_db"
COLLECTION_NAME = "enterprise_documents"


def split_into_chunks(text):
    chunks = []
    start = 0

    while start < len(text):
        end = start + CHUNK_SIZE
        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        start += CHUNK_SIZE - CHUNK_OVERLAP

    return chunks


@celery_app.task(bind=True, name="tasks.ingest_document")
def ingest_document(self, path):

    filename = os.path.basename(path)

    print(f"Starting ingestion: {filename}")

    # 1. Load document
    documents = load_document(path)

    all_chunks = []
    all_metadata = []

    creation_date = datetime.now(timezone.utc).isoformat()

    # 2. Split document into chunks
    for document in documents:

        chunks = split_into_chunks(document["text"])

        for chunk in chunks:
            all_chunks.append(chunk)

            all_metadata.append({
                "source": filename,
                "page": str(document.get("page_or_section", "")),
                "section_heading": str(
                    document.get("section_heading", "")
                ),
                "creation_date": creation_date
            })

    if not all_chunks:
        raise ValueError("No text found in the document.")

    print(f"Total chunks created: {len(all_chunks)}")

    # 3. Generate embeddings
    model = SentenceTransformer(MODEL_NAME)

    embeddings = model.encode(
        all_chunks,
        show_progress_bar=True
    ).tolist()

    print("Document embeddings generated.")

    # 4. Store in ChromaDB
    os.makedirs(CHROMA_PATH, exist_ok=True)

    client = chromadb.PersistentClient(path=CHROMA_PATH)

    collection = client.get_or_create_collection(
        name=COLLECTION_NAME
    )

    # Remove previous chunks for this source
    collection.delete(
        where={"source": filename}
    )

    # Store in batches
    batch_size = 100

    for start in range(0, len(all_chunks), batch_size):

        end = start + batch_size

        collection.add(
            ids=[
                str(uuid4())
                for _ in all_chunks[start:end]
            ],
            documents=all_chunks[start:end],
            embeddings=embeddings[start:end],
            metadatas=all_metadata[start:end]
        )

    print(f"Ingestion completed: {filename}")

    return {
        "status": "SUCCESS",
        "filename": filename,
        "total_chunks": len(all_chunks),
        "message": "Document embedded and stored successfully."
    }
