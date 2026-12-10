
import os
import io
import time
import requests
import pymupdf
import pandas as pd
import pytesseract

from PIL import Image
from docx import Document
from bs4 import BeautifulSoup


# ==========================================
# 1. FETCH HTML WEBPAGE
# ==========================================

def fetch_html(url, output_path):
    response = requests.get(url, timeout=30)
    response.raise_for_status()

    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as file:
        file.write(response.text)

    print(f"HTML page saved: {output_path}")


# ==========================================
# 2. UNIFIED DOCUMENT LOADER
# ==========================================

def load_document(path):
    extension = os.path.splitext(path)[1].lower()
    filename = os.path.basename(path)

    supported_extensions = [
        ".pdf", ".docx", ".xlsx", ".html", ".htm"
    ]

    if extension not in supported_extensions:
        raise ValueError(
            f"Unsupported file type: {extension}. "
            "Supported types: PDF, DOCX, XLSX, HTML."
        )

    if not os.path.isfile(path):
        raise FileNotFoundError(f"File not found: {path}")

    documents = []

    # ---------- PDF WITH OCR FALLBACK ----------
    if extension == ".pdf":

        with pymupdf.open(path) as pdf:

            for page_number, page in enumerate(pdf, start=1):
                text = page.get_text("text").strip()
                extraction_method = "text"

                # OCR scanned pages or pages with very little text
                if len(text) < 30:
                    pix = page.get_pixmap(
                        matrix=pymupdf.Matrix(2, 2),
                        alpha=False
                    )

                    image = Image.open(
                        io.BytesIO(pix.tobytes("png"))
                    )

                    text = pytesseract.image_to_string(
                        image,
                        lang="eng"
                    ).strip()

                    extraction_method = "ocr"

                if text:
                    documents.append({
                        "text": text,
                        "source": path,
                        "page_or_section": f"Page {page_number}",
                        "metadata": {
                            "source_type": "pdf",
                            "file_name": filename,
                            "page_number": page_number,
                            "extraction_method": extraction_method
                        }
                    })

    # ---------- DOCX ----------
    elif extension == ".docx":

        doc = Document(path)

        for index, paragraph in enumerate(doc.paragraphs, start=1):
            text = paragraph.text.strip()

            if text:
                documents.append({
                    "text": text,
                    "source": path,
                    "page_or_section": f"Paragraph {index}",
                    "metadata": {
                        "source_type": "docx",
                        "file_name": filename,
                        "paragraph_number": index
                    }
                })

        # Extract Word tables
        for table_number, table in enumerate(doc.tables, start=1):

            for row_number, row in enumerate(table.rows, start=1):
                values = [
                    cell.text.strip()
                    for cell in row.cells
                ]

                text = " | ".join(
                    value for value in values if value
                )

                if text:
                    documents.append({
                        "text": text,
                        "source": path,
                        "page_or_section": (
                            f"Table {table_number}, Row {row_number}"
                        ),
                        "metadata": {
                            "source_type": "docx",
                            "file_name": filename,
                            "table_number": table_number,
                            "row_number": row_number
                        }
                    })

    # ---------- XLSX ----------
    elif extension == ".xlsx":

        sheets = pd.read_excel(path, sheet_name=None)

        for sheet_name, df in sheets.items():
            df = df.fillna("")

            for row_number, (_, row) in enumerate(
                df.iterrows(), start=1
            ):
                fields = []

                for column, value in row.items():
                    if pd.notna(value) and str(value).strip():
                        fields.append(f"{column}: {value}")

                if fields:
                    documents.append({
                        "text": ", ".join(fields),
                        "source": path,
                        "page_or_section": (
                            f"Sheet {sheet_name}, Row {row_number}"
                        ),
                        "metadata": {
                            "source_type": "xlsx",
                            "file_name": filename,
                            "sheet_name": str(sheet_name),
                            "row_number": row_number
                        }
                    })

    # ---------- HTML ----------
    elif extension in [".html", ".htm"]:

        with open(path, "r", encoding="utf-8") as file:
            html = file.read()

        soup = BeautifulSoup(html, "html.parser")

        for element in soup([
            "nav", "script", "style", "footer",
            "header", "aside"
        ]):
            element.decompose()

        text = soup.get_text(separator="\n", strip=True)

        if text:
            documents.append({
                "text": text,
                "source": path,
                "page_or_section": "HTML page",
                "metadata": {
                    "source_type": "html",
                    "file_name": filename,
                    "section": "HTML page"
                }
            })

    return documents


# ==========================================
# 3. TEST ALL FOUR FILE TYPES
# ==========================================

if __name__ == "__main__":

    test_files = [
        "data/policies/day1_policy.pdf",
        "data/policies/day2_policy.pdf",
        "data/policies/large_policy.pdf",
        "data/exports/employees.docx",
        "data/exports/enterprise_data.xlsx",
        "data/sample.html"
    ]

    print("\n========== UNIFIED LOADER TEST ==========")

    print(
        f"\n{'File type':<15}"
        f"{'Items extracted':<20}"
        f"{'Time (seconds)':<18}"
    )

    print("-" * 53)

    for path in test_files:

        if not os.path.isfile(path):
            print(f"\nSkipping missing test file: {path}")
            continue

        start_time = time.perf_counter()

        documents = load_document(path)

        elapsed = time.perf_counter() - start_time

        file_type = os.path.splitext(path)[1].upper()

        print(
            f"{file_type:<15}"
            f"{len(documents):<20}"
            f"{elapsed:.4f}"
        )

        if documents:
            print("Sample:", documents[0]["text"][:150])
            print("Metadata:", documents[0]["metadata"])

        print()

    print("========== ERROR HANDLING TEST ==========")

    try:
        load_document("data/example.txt")
    except ValueError as error:
        print(error)

    print("\n========== MISSING FILE TEST ==========")

    try:
        load_document("data/missing.pdf")
    except FileNotFoundError as error:
        print(error)
