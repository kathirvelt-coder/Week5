
import json
import os
from datetime import datetime, timezone

from file_hash import file_hash


REGISTRY_PATH = "index_registry.json"


def load_registry():
    if os.path.exists(REGISTRY_PATH):
        with open(REGISTRY_PATH, "r", encoding="utf-8") as file:
            return json.load(file)

    return {}


def save_registry(registry):
    with open(REGISTRY_PATH, "w", encoding="utf-8") as file:
        json.dump(registry, file, indent=4)


def needs_reindex(path):
    registry = load_registry()
    filename = os.path.basename(path)

    if filename not in registry:
        return True

    current_hash = file_hash(path)
    stored_hash = registry[filename]["hash"]

    return current_hash != stored_hash


def register_file(path, pages):
    registry = load_registry()
    current_hash = file_hash(path)
    filename = os.path.basename(path)
    now = datetime.now(timezone.utc).isoformat()

    if filename in registry:
        registry[filename]["hash"] = current_hash
        registry[filename]["pages"] = pages
        registry[filename]["last_synced_at"] = now
    else:
        registry[filename] = {
            "hash": current_hash,
            "file_name": filename,
            "pages": pages,
            "created_date": now,
            "last_synced_at": now
        }

    save_registry(registry)


if __name__ == "__main__":
    files = [
        "data/policy.pdf",
        "data/leave.docx",
        "data/new.xlsx"
    ]

    for path in files:
        if needs_reindex(path):
            print(f"{os.path.basename(path)} -> needs re-indexing")
        else:
            print(f"{os.path.basename(path)} unchanged -> skipped")
