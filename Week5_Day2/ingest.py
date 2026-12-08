
import os
import json
from datetime import datetime, timezone

from unified_loader import load_document
from file_hash import file_hash
from index_registry import load_registry, save_registry, needs_reindex

CHUNK_SIZE = 500
CHUNK_OVERLAP = 50
OUTPUT_PATH = "output/chunks.json"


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


def load_existing_chunks():
    if os.path.exists(OUTPUT_PATH):
        with open(OUTPUT_PATH, "r", encoding="utf-8") as file:
            return json.load(file)
    return []


def ingest_file(path):
    filename = os.path.basename(path)
    print(f"{filename} -> re-indexing")

    documents = load_document(path)
    all_chunks = []
    creation_date = datetime.now(timezone.utc).isoformat()

    for document in documents:
        chunks = split_into_chunks(document["text"])

        for chunk in chunks:
            all_chunks.append({
                "text": chunk,
                "metadata": {
                    "source": filename,
                    "page": document.get("page_or_section", ""),
                    "section_heading": document.get("section_heading", ""),
                    "creation_date": creation_date
                }
            })

    registry = load_registry()
    current_hash = file_hash(path)

    if filename in registry:
        registry[filename]["hash"] = current_hash
        registry[filename]["pages"] = len(documents)
        registry[filename]["last_synced_at"] = creation_date
    else:
        registry[filename] = {
            "hash": current_hash,
            "file_name": filename,
            "pages": len(documents),
            "created_date": creation_date,
            "last_synced_at": creation_date
        }

    save_registry(registry)

    print(f"{filename} -> re-indexed ({len(all_chunks)} chunks)")
    return all_chunks


def save_chunks(chunks):
    os.makedirs("output", exist_ok=True)

    with open(OUTPUT_PATH, "w", encoding="utf-8") as file:
        json.dump(chunks, file, indent=4, ensure_ascii=False)

    print(f"Chunks saved to {OUTPUT_PATH}")


if __name__ == "__main__":
    files = [
        "data/policy.pdf",
        "data/leave.docx",
        "data/new.xlsx"
    ]

    existing_chunks = load_existing_chunks()
    output_exists = os.path.exists(OUTPUT_PATH)

    existing_sources = {
        chunk.get("metadata", {}).get("source")
        for chunk in existing_chunks
    }

    changed_chunks = []
    changed_files = []

    for path in files:
        filename = os.path.basename(path)

        if (
            not output_exists
            or filename not in existing_sources
            or needs_reindex(path)
        ):
            changed_files.append(filename)
            changed_chunks.extend(ingest_file(path))
        else:
            print(f"{filename} unchanged -> skipped")

    unchanged_chunks = [
        chunk for chunk in existing_chunks
        if chunk.get("metadata", {}).get("source") not in changed_files
    ]

    final_chunks = unchanged_chunks + changed_chunks

    if changed_files:
        save_chunks(final_chunks)
    else:
        print("All files unchanged. No re-indexing required.")

    print("\nTotal chunks stored:", len(final_chunks))
