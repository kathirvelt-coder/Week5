
import pandas as pd
from docx import Document
import json


# ==========================================
# 1. WORD DOCUMENT PARSING
# ==========================================

def parse_word(file_path):
    doc = Document(file_path)

    print("\n========== WORD DOCUMENT PARSING ==========")

    headings = []
    all_tables = []

    # Read every paragraph and its style
    print("\n--- PARAGRAPHS AND STYLES ---")

    for paragraph in doc.paragraphs:
        text = paragraph.text.strip()
        style = paragraph.style.name if paragraph.style else "No Style"

        if text:
            print(f"Style: {style} | Text: {text}")

            if style.startswith("Heading"):
                headings.append(text)

    print(f"\nHeadings found: {len(headings)}")

    # Read every table
    print("\n--- WORD TABLES ---")

    for table_number, table in enumerate(doc.tables, start=1):
        print(f"\nTable {table_number}")

        # Read header cells using table.cell(r, c).text
        headers = []

        for c in range(len(table.columns)):
            header = table.cell(0, c).text.strip()

            if not header:
                header = f"Column_{c + 1}"

            headers.append(header)

        # Make duplicate column names unique
        unique_headers = []
        for header in headers:
            name = header
            count = 2

            while name in unique_headers:
                name = f"{header}_{count}"
                count += 1

            unique_headers.append(name)

        table_records = []

        # Read every data row and every cell
        for r in range(1, len(table.rows)):
            record = {}

            for c in range(len(table.columns)):
                value = table.cell(r, c).text.strip()

                # Handle empty cells
                record[unique_headers[c]] = value if value else ""

            table_records.append(record)

        all_tables.append(table_records)

        print(f"Table {table_number} records:")
        print(table_records)

    print(f"\nTotal tables: {len(all_tables)}")

    return headings, all_tables


# ==========================================
# 2. EXCEL WORKBOOK PARSING
# ==========================================

def parse_excel(file_path):
    print("\n========== EXCEL WORKBOOK PARSING ==========")

    # Read all sheets into a dictionary of DataFrames
    sheets = pd.read_excel(file_path, sheet_name=None)

    rag_documents = []

    print("\n--- SHEET DETAILS ---")

    for sheet_name, df in sheets.items():
        print(f"\nSheet: {sheet_name}")
        print(f"Shape: {df.shape}")

        # Handle empty cells safely
        df = df.fillna("")

        # Convert every row into RAG-ready text
        for _, row in df.iterrows():

            if sheet_name == "Employees":
                name = row.get("Name", "")
                department = row.get("Department", "")
                salary = row.get("Salary", "")

                sentence = (
                    f"Employee {name} in {department} "
                    f"earns {salary}"
                )

            else:
                # Generic sentence for other sheets
                fields = []

                for column, value in row.items():
                    if value != "":
                        fields.append(f"{column}: {value}")

                sentence = (
                    f"{sheet_name} record: " + ", ".join(fields)
                )

            rag_documents.append({
                "source": sheet_name,
                "text": sentence
            })

    print("\n--- RAG-READY SAMPLE TEXT ---")

    for document in rag_documents[:5]:
        print(document["text"])

    print(f"\nTotal RAG documents created: {len(rag_documents)}")

    return rag_documents


# ==========================================
# 3. MAIN PROGRAM
# ==========================================

if __name__ == "__main__":

    # Parse Word document
    headings, word_tables = parse_word("data/employees.docx")

    # Parse Excel workbook
    excel_documents = parse_excel("data/enterprise_data.xlsx")

    # Save extracted information as JSON
    output = {
        "headings": headings,
        "word_tables": word_tables,
        "excel_documents": excel_documents
    }

    with open("data/parsed_output.json", "w", encoding="utf-8") as file:
        json.dump(output, file, indent=4, ensure_ascii=False)

    print("\nParsed output saved to data/parsed_output.json")
