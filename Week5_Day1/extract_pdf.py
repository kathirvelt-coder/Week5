
import pymupdf
import json
import os
import time

PDF_PATH = "data/policy.pdf"
OUTPUT_DIR = "output/pages"

os.makedirs(OUTPUT_DIR, exist_ok=True)


def extract_headings(page, page_number):
    headings = []

    page_data = page.get_text("dict")

    for block in page_data["blocks"]:
        if "lines" not in block:
            continue

        for line in block["lines"]:
            for span in line["spans"]:
                text = span["text"].strip()
                font_size = span["size"]

                if text and font_size >= 16:
                    headings.append((text, page_number))

    return headings


def extract_pdf():

    doc = pymupdf.open(PDF_PATH)

    all_headings = []

    print(f"Pages: {len(doc)}")

    for page_index, page in enumerate(doc):

        page_number = page_index + 1

        start_time = time.perf_counter()

        # Extract complete page text
        page_text = page.get_text("text")

        # Extract layout blocks from page 1
        if page_number == 1:
            blocks = page.get_text("blocks")

            print("\nFirst 3 Layout Blocks:")
            for block in blocks[:3]:
                print(block)

        # Detect headings
        headings = extract_headings(page, page_number)
        all_headings.extend(headings)

        # Save page information as JSON
        page_data = {
            "source": os.path.basename(PDF_PATH),
            "page": page_number,
            "text": page_text,
            "headings": [heading[0] for heading in headings]
        }

        output_path = os.path.join(
            OUTPUT_DIR,
            f"page_{page_number}.json"
        )

        with open(output_path, "w", encoding="utf-8") as file:
            json.dump(
                page_data,
                file,
                indent=4,
                ensure_ascii=False
            )

        elapsed = time.perf_counter() - start_time

        print(f"Page {page_number}: {elapsed:.4f} seconds")

    print("\nDetected Headings:")
    print(all_headings)

    print(f"\nTotal Pages: {len(doc)}")
    print(f"Total Headings: {len(all_headings)}")

    doc.close()


if __name__ == "__main__":
    extract_pdf()
