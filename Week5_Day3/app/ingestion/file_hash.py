
import hashlib


def file_hash(path):
    sha256 = hashlib.sha256()

    with open(path, "rb") as file:
        for chunk in iter(lambda: file.read(4096), b""):
            sha256.update(chunk)

    return sha256.hexdigest()


if __name__ == "__main__":
    files = [
        "data/policy.pdf",
        "data/leave.docx",
        "data/new.xlsx"
    ]

    for path in files:
        print(f"{path} -> {file_hash(path)}")
