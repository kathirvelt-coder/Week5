
import re
from difflib import SequenceMatcher

import pymupdf
import pytesseract
from pdf2image import convert_from_path

POPPLER_PATH = (
    r"C:\Users\LENOVO\Downloads\Release-26.09.0-0 (1)"
    r"\poppler-26.09.0\Library\bin"
)


def extract_text(pdf_path):
    """Extract text normally; use OCR when a page has fewer than 20 characters."""

    doc = pymupdf.open(pdf_path)
    results = []

    try:
        for page_number, page in enumerate(doc, start=1):
            # First attempt: normal PDF text extraction
            text = page.get_text("text").strip()

            if len(text) < 20:
                print(f"Page {page_number}: Normal text insufficient. Using OCR...")

                # Convert only the required page into an image
                images = convert_from_path(
                    pdf_path,
                    dpi=300,
                    first_page=page_number,
                    last_page=page_number,
                    poppler_path=POPPLER_PATH
                )

                # Second attempt: OCR
                text = pytesseract.image_to_string(
                    images[0],
                    lang="eng"
                ).strip()

                method = "OCR"
            else:
                method = "Normal Extraction"

            results.append({
                "page": page_number,
                "method": method,
                "text": text
            })

            print(f"Page {page_number}: {method}")
            print(f"Extracted characters: {len(text)}")

    finally:
        doc.close()

    return results


if __name__ == "__main__":
    print("\n--- DIGITAL PDF TEST ---")
    digital_results = extract_text("data/policy.pdf")

    print("\n--- SCANNED PDF TEST ---")
    scanned_results = extract_text("data/scanned_policy.pdf")

    print("\n--- SCANNED PDF OCR TEXT ---")
    print(scanned_results[0]["text"])

    # Compare original digital text with OCR text
    original_text = digital_results[0]["text"]
    ocr_text = scanned_results[0]["text"]

    # Normalize text into lowercase words
    original_words = re.findall(r"\b\w+\b", original_text.lower())
    ocr_words = re.findall(r"\b\w+\b", ocr_text.lower())

    # Calculate approximate word-match accuracy
    accuracy = SequenceMatcher(
        None,
        original_words,
        ocr_words,
        autojunk=False
    ).ratio() * 100

    print("\n--- OCR ACCURACY COMPARISON ---")
    print(f"Original word count: {len(original_words)}")
    print(f"OCR word count: {len(ocr_words)}")
    print(f"Approximate word-match accuracy: {accuracy:.2f}%")
