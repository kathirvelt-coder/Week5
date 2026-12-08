# Week 5 – Day 1: RAG + Enterprise Data

## Task 1: Digital PDF Extraction

### Objective
Extract text and headings from a 12-page digital employee policy PDF using PyMuPDF.

### Technologies
- Python 3.13
- PyMuPDF
- JSON

### Features
1. Extract text page by page.
2. Extract layout blocks using `page.get_text("blocks")`.
3. Detect headings using font size.
4. Save each page as a separate JSON file.
5. Measure extraction time per page.

### Project Structure

```text
Week5_Day1/
├── data/
│   └── policy.pdf
├── output/
│   └── pages/
│       ├── page_1.json
│       └── ...
├── extract_pdf.py
├── requirements.txt
└── .gitignore
```

### Execution

```bash
pip install -r requirements.txt
python extract_pdf.py
```

### Results
- Total pages extracted: 12
- Total detected headings: 13
- JSON files generated: 12
- Layout blocks: First 3 blocks printed successfully
- Extraction time: Measured for every page

### Concepts Learned
- PyMuPDF
- PDF text extraction
- Layout block extraction
- Font-size-based heading detection
- Structured JSON output
- Performance measurement

## Task 2 – Scanned PDF Extraction and OCR

### Objective
Extract text from scanned PDFs using OCR as a fallback when normal PDF text extraction returns fewer than 20 characters.

### Technologies
- PyMuPDF – normal PDF text extraction
- pdf2image – converts PDF pages into images
- Tesseract OCR – recognizes text in scanned images
- pytesseract – Python interface for Tesseract
- Poppler – PDF rendering dependency

### Implementation
Created `ocr_extract.py` with an `extract_text(pdf_path)` function.

1. First, PyMuPDF attempts normal text extraction.
2. If a page contains fewer than 20 characters, it is converted into an image.
3. Tesseract OCR extracts text from that image.
4. The function returns page number, extraction method, and extracted text.

### OCR Accuracy Comparison

| Metric | Result |
|---|---:|
| Original word count | 80 |
| OCR word count | 80 |
| Approximate word-match accuracy | 100% |

The comparison uses Python's `SequenceMatcher` on normalized word sequences.

### Three Common OCR Failure Reasons and Improvements

1. **Low resolution or blurry images**
   - Problem: Characters become difficult to recognize.
   - Improvement: Scan documents at 300 DPI or higher.

2. **Skewed or rotated pages**
   - Problem: Text alignment affects character recognition.
   - Improvement: Deskew and rotate pages before OCR.

3. **Incorrect or missing language data**
   - Problem: Tesseract may misread words from an unsupported language.
   - Improvement: Install the required language data and specify the correct language, such as `eng` or `tam`.

### Result
Successfully tested normal PDF extraction and automatic OCR fallback. The scanned sample achieved an approximate word-match accuracy of 100%.

## Task 2: HTML Parsing and Unified Document Loader

### Features

- Fetch HTML pages using Requests.
- Parse HTML using BeautifulSoup.
- Remove navigation, scripts, styles, footers, headers and sidebars.
- Extract clean text using `get_text(separator="\n", strip=True)`.
- Implement a unified `load_document(path)` function.
- Support PDF, DOCX, XLSX and HTML files.
- Return text, source and page_or_section metadata.
- Handle unsupported file types and missing files.

### Test Results

| File Type | Items Extracted | Time (seconds) |
|---|---:|---:|
| PDF | 12 | 0.0109 |
| DOCX | 26 | 0.0234 |
| XLSX | 470 | 0.6043 |
| HTML | 1 | 0.2194 |

### Error Handling

- Unsupported file: ValueError
- Missing file: FileNotFoundError

### Run

```bash
python unified_loader.py
```
