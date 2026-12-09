# Week 5 Day 3 – Enterprise Document RAG

## Project Overview

This project implements an Enterprise Document RAG (Retrieval-Augmented Generation) assistant. It processes company policy documents and CSV exports, retrieves relevant information, answers employee questions, and uses database tools for employee-related queries.

The application uses a local Ollama LLM with the `qwen2.5:3b` model.

## Features

### 1. Multi-Source Document Ingestion

- Extracts text from PDF documents.
- Reads CSV employee and leave records.
- Supports DOCX, XLSX, and HTML document extraction through the unified loader.
- Splits extracted content into overlapping text chunks.
- Attaches metadata such as file name, source type, and page or record information.

### 2. Incremental Indexing

- Uses SHA-256 hashing to identify file changes.
- Skips files that have not changed.
- Reprocesses modified files.
- Stores file hashes and synchronization timestamps in `index_registry.json`.

### 3. RAG Pipeline

- Uses ChromaDB as the vector database.
- Uses Sentence Transformers (`all-MiniLM-L6-v2`) to generate embeddings.
- Supports semantic vector search and keyword-based retrieval.
- Generates answers using Ollama.
- Returns document sources with answers.

### 4. Hybrid Search – BM25 and Vector Search

The project implements three retrieval approaches:

**BM25 Search**
- Uses the `rank_bm25` library.
- Builds a BM25 index over all 644 indexed document chunks.
- Performs keyword-based retrieval.
- Helps identify exact terms, employee names, and identifiers.

**Vector Search**
- Uses Sentence Transformers to generate embeddings.
- Retrieves chunks based on semantic similarity.
- Helps identify relevant information even when the question uses different wording.

**Hybrid Search using Reciprocal Rank Fusion (RRF)**
- Combines BM25 and vector search rankings.
- Uses Reciprocal Rank Fusion to calculate combined scores.
- Supports a configurable weight to balance both retrieval methods.

RRF scoring:

`score = BM25_weight / (60 + BM25_rank) + Vector_weight / (60 + Vector_rank)`

The weights control the contribution of each search method.

### 5. Mock Database Tools

The project includes mock employee, leave, and payslip data.

Available tools:

- `get_leave_balance(emp_id)`
- `get_payslip(emp_id, month)`
- `count_employees(department)`

These tools retrieve structured information from the mock database.

### 6. Intelligent Question Routing

The router determines which component should answer a question:

- **RAG:** Company policies and workplace guidelines.
- **Database:** Employee counts, leave balances, and payslips.
- **Both:** Questions requiring policy information and employee data.
- **Unknown:** Questions that cannot be classified.

## Project Structure

```text
Week5_Day3/
│
├── app/
│   ├── database/
│   │   ├── mock_db.py
│   │   └── safe_queries.py
│   │
│   ├── ingestion/
│   │   ├── csv_loader.py
│   │   ├── file_hash.py
│   │   ├── index_registry.py
│   │   ├── pipeline.py
│   │   └── unified_loader.py
│   │
│   ├── rag/
│   │   ├── retriever.py
│   │   ├── answer.py
│   │   └── evaluate_search.py
│   │
│   ├── router/
│   │   ├── __init__.py
│   │   └── __main__.py
│   │
│   ├── tools/
│   │   ├── database_tools.py
│   │   └── tool_agent.py
│   │
│   └── llm.py
│
├── data/
│   ├── policies/
│   └── exports/
│
├── requirements.txt
└── README.md
```

## Technologies Used

- Python
- Ollama
- Qwen 2.5 3B
- ChromaDB
- Sentence Transformers
- BM25 (`rank_bm25`)
- PyMuPDF
- Pandas
- Python-docx
- BeautifulSoup
- OpenPyXL

FastAPI is not required for the current command-line router implementation.

## Installation

Clone the repository:

```bash
git clone https://github.com/kathirvelt-coder/Week5.git
cd Week5_Day3
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows:

```cmd
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Install and start Ollama separately, then download the model:

```bash
ollama pull qwen2.5:3b
```

## Running the Project

Run the ingestion pipeline:

```bash
python -m app.ingestion.pipeline
```

Run the question router and its test questions:

```bash
python -m app.router
```

Run the retrieval demonstrations:

```bash
python -m app.rag.retriever
```

Run the BM25, vector, and hybrid search evaluation:

```bash
python -m app.rag.evaluate_search
```

## Test Results

### 1. Ingestion Tests

| Test | Result |
|---|---|
| PDF ingestion | Passed |
| CSV ingestion | Passed |
| Metadata extraction | Passed |
| Chunk generation | Passed |
| Unchanged-file detection | Passed |
| Modified-file detection | Passed |
| Restored-file verification | Passed |

Five source files were tested: three PDF policy documents and two CSV exports.

A total of 644 document chunks were indexed.

### 2. Router Tests

Eight questions were tested:

| Category | Questions | Result |
|---|---:|---|
| Policy / RAG | 3 | Passed |
| Database | 3 | Passed |
| Mixed | 2 | Passed |
| **Total** | **8** | **8/8 passed** |

The tests covered policy retrieval, employee counts, leave balances, payslips, and mixed policy/database questions.

### 3. BM25 vs Vector Search Evaluation

Ten questions were used to evaluate whether the expected information appeared within the top three retrieved chunks.

| Search Method | Correct Hits | Hit Rate @ 3 |
|---|---:|---:|
| BM25 | 8/10 | 80% |
| Vector Search | 9/10 | 90% |

### 4. Hybrid Search Evaluation

The same ten questions were evaluated using three different BM25 weights.

| BM25 Weight | Vector Weight | Correct Hits | Hit Rate @ 3 |
|---:|---:|---:|---:|
| 0.25 | 0.75 | 9/10 | 90% |
| 0.50 | 0.50 | 9/10 | 90% |
| 0.75 | 0.25 | 8/10 | 80% |

**Best observed hit rate:** 90%, achieved by both 0.25 and 0.50 BM25 weights.

A balanced weight of 0.50 is a reasonable default because it gives equal importance to keyword and semantic retrieval. The 0.25 setting also achieved the same measured hit rate and gives greater importance to vector search.

### 5. BM25 vs Vector – Observations

1. BM25 performs well for exact keyword matching, employee names, and specific identifiers.
2. Vector search performs well for semantic meaning and alternative question wording.
3. BM25 can miss paraphrased questions, while vector search may miss exact identifiers.
4. Hybrid search combines lexical matching and semantic similarity to improve retrieval coverage.

## Important Notes

- The database currently uses mock in-memory Python data, not a live PostgreSQL connection.
- Ollama must be running locally for LLM responses and tool selection.
- ChromaDB stores the document embeddings locally.
- Do not commit `.env`, virtual environments, or generated database files to GitHub.
- Ensure the required source documents and CSV files are available before running ingestion.
- Search evaluation results are based on the ten test questions and may vary with the dataset and retrieval configuration.

## Author

Week 5 Day 3 – Enterprise Document RAG Project