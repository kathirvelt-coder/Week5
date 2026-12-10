
import json
import os
from datetime import datetime, timezone

from .file_hash import file_hash


REGISTRY_PATH = "index_registry.json"


def get_file_key(path):
    return os.path.normpath(path).replace("\\", "/")


def load_registry():
    if not os.path.exists(REGISTRY_PATH):
        return {}

    with open(REGISTRY_PATH, "r", encoding="utf-8") as file:
        return json.load(file)


def save_registry(registry):
    with open(REGISTRY_PATH, "w", encoding="utf-8") as file:
        json.dump(registry, file, indent=4)


def get_file_record(path):
    return load_registry().get(get_file_key(path))


def needs_reindex(path):
    if not os.path.isfile(path):
        return False

    record = get_file_record(path)

    if record is None:
        return True

    return file_hash(path) != record.get("hash")


def register_file(path, pages, chunk_ids=None, allowed_roles=None):
    registry = load_registry()

    current_hash = file_hash(path)
    file_key = get_file_key(path)
    filename = os.path.basename(path)
    now = datetime.now(timezone.utc).isoformat()

    previous = registry.get(file_key, {})

    registry[file_key] = {
        "hash": current_hash,
        "file_name": filename,
        "file_path": file_key,
        "pages": pages,
        "chunk_ids": chunk_ids or [],
        "allowed_roles": allowed_roles or ["Employee", "HR"],
        "created_date": previous.get("created_date", now),
        "last_synced_at": now
    }

    save_registry(registry)


if __name__ == "__main__":
    for path in [
        "data/policies/day1_policy.pdf",
        "data/policies/scanned_policy.pdf",
        "data/exports/hr_handbook.docx",
        "data/exports/hr_enterprise_data.xlsx"
    ]:
        if not os.path.isfile(path):
            print("Missing:", path)
        elif needs_reindex(path):
            print("Needs indexing:", path)
        else:
            print("Unchanged - skip:", path)
