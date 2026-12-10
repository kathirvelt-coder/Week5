
import os

from app.ingestion.unified_loader import load_document
from app.ingestion.csv_loader import load_csv
from app.ingestion.index_registry import needs_reindex, register_file


POLICY_DIR = "data/policies"
EXPORT_DIR = "data/exports"


def chunk_documents(documents, chunk_size=1000, overlap=150):
    """Split extracted documents into smaller text chunks."""

    chunks = []

    for document in documents:
        text = document["text"]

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


def ingest_file(path):
    """Load, chunk, and register one source file."""

    if not needs_reindex(path):
        return {
            "file": path,
            "status": "skipped",
            "chunks": 0
        }

    extension = os.path.splitext(path)[1].lower()

    if extension == ".csv":
        documents = load_csv(path)
    else:
        documents = load_document(path)

    chunks = chunk_documents(documents)

    # Register only after successful extraction and chunking
    register_file(path, len(chunks))

    return {
        "file": path,
        "status": "processed",
        "chunks": len(chunks)
    }


def run_ingestion():
    """Ingest all policy PDFs and CSV exports."""

    files = []

    for folder in [POLICY_DIR, EXPORT_DIR]:
        if os.path.isdir(folder):
            for filename in sorted(os.listdir(folder)):
                path = os.path.join(folder, filename)

                if os.path.isfile(path):
                    files.append(path)

    summary = []

    for path in files:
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

    total_chunks = 0

    for item in summary:
        print(f"\nFile: {item['file']}")
        print(f"Status: {item['status']}")

        if item["status"] != "failed":
            print(f"Chunks: {item['chunks']}")
            total_chunks += item["chunks"]
        else:
            print(f"Error: {item['error']}")

    print("\n========== TOTALS ==========")
    print(f"Files discovered: {len(files)}")
    print(f"Files processed: {sum(x['status'] == 'processed' for x in summary)}")
    print(f"Files skipped: {sum(x['status'] == 'skipped' for x in summary)}")
    print(f"Files failed: {sum(x['status'] == 'failed' for x in summary)}")
    print(f"Total chunks processed: {total_chunks}")


if __name__ == "__main__":
    run_ingestion()
