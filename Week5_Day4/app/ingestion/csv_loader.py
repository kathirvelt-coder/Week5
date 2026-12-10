
import csv
import os


def load_csv(path):
    """
    Read a CSV file and convert each row into a text document
    with metadata for RAG ingestion.
    """

    documents = []

    filename = os.path.basename(path)
    record_type = os.path.splitext(filename)[0]

    with open(path, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        for row_number, row in enumerate(reader, start=1):

            # Convert CSV columns into readable text
            text_parts = []

            for key, value in row.items():
                if key and value:
                    label = key.replace("_", " ").title()
                    text_parts.append(f"{label}: {value}")

            text = (
                f"Record type: {record_type}\n"
                + "\n".join(text_parts)
            )

            # Store useful metadata
            metadata = {
                "source_type": "csv",
                "file_name": filename,
                "record_type": record_type,
                "row_number": row_number
            }

            if row.get("emp_id"):
                metadata["emp_id"] = str(row["emp_id"])

            documents.append({
                "text": text,
                "source": path,
                "page_or_section": f"Row {row_number}",
                "metadata": metadata
            })

    return documents


if __name__ == "__main__":
    files = [
        "data/exports/employees.csv",
        "data/exports/leaves.csv"
    ]

    for file_path in files:
        records = load_csv(file_path)

        print(f"\nFile: {file_path}")
        print(f"Total records: {len(records)}")

        if records:
            print("\nFirst record:")
            print(records[0]["text"])
            print("\nMetadata:")
            print(records[0]["metadata"])
