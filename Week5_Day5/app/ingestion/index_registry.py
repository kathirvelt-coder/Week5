
import json
import os
from datetime import datetime, timezone

from .file_hash import file_hash


REGISTRY_PATH = "index_registry.json"


def get_file_key(path):
    """Create a consistent path-based key for each file."""
    return os.path.normpath(path).replace("\\", "/")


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
    file_key = get_file_key(path)

    if file_key not in registry:
        return True

    current_hash = file_hash(path)
    stored_hash = registry[file_key]["hash"]

    return current_hash != stored_hash


def register_file(path, pages):
    registry = load_registry()

    current_hash = file_hash(path)
    file_key = get_file_key(path)
    filename = os.path.basename(path)
    now = datetime.now(timezone.utc).isoformat()

    if file_key in registry:
        registry[file_key]["hash"] = current_hash
        registry[file_key]["pages"] = pages
        registry[file_key]["last_synced_at"] = now

    else:
        registry[file_key] = {
            "hash": current_hash,
            "file_name": filename,
            "file_path": file_key,
            "pages": pages,
            "created_date": now,
            "last_synced_at": now
        }

    save_registry(registry)


if __name__ == "__main__":
    files = [
        "data/policies/day1_policy.pdf",
        "data/policies/day2_policy.pdf",
        "data/policies/large_policy.pdf",
        "data/exports/employees.csv",
        "data/exports/leaves.csv"
    ]

    print("========== INCREMENTAL INDEX CHECK ==========")

    for path in files:
        if not os.path.isfile(path):
            print(f"Missing file: {path}")
            continue

        if needs_reindex(path):
            print(f"{path} -> needs indexing")
        else:
            print(f"{path} -> unchanged, skip indexing")
