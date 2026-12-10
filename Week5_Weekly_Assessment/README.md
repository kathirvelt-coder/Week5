# Enterprise HR Assistant — Week 5 Weekly Assessment

## Overview
An enterprise HR assistant that searches policy documents and retrieves structured HR information using RAG, hybrid search, reranking, and approved database tools.

## Features
- Multi-format ingestion: PDF, scanned PDF (OCR), DOCX, and XLSX.
- File hashing and incremental indexing to skip unchanged documents.
- Background ingestion through FastAPI BackgroundTasks.
- BM25 and vector search with Reciprocal Rank Fusion.
- CrossEncoder reranking.
- Role-based document access for employees and HR.
- Read-only SQLite database queries using parameterized SQL.
- Question routing between RAG, database tools, or both.
- Golden dataset and RAGAS evaluation scripts.
- Connector synchronization design for Google Drive, SharePoint, and Jira.

## Project Setup

```cmd
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
```

Install and start Ollama separately, and ensure the `qwen2.5:3b` model is available:

```cmd
ollama pull qwen2.5:3b
```

## Run the Application

From the project root:

```cmd
python -m uvicorn app.main:app --reload
```

Open the API documentation:

http://127.0.0.1:8000/docs

## Run Ingestion

```cmd
python -m app.ingestion.pipeline
```

Use `POST /ingest` to start background ingestion and `GET /ingest/status/{task_id}` to check its status.

## Run Search Evaluation

```cmd
python -m app.rag.evaluate_search
```

## Run Targeted Answer Checks

```cmd
python -m app.evaluation.test_generation_fix
```

## Project Results

See the `results/` directory for:
- `CLIENT_REPORT.md`
- Search evaluation results
- RAGAS prediction and score files

See `CONNECTOR_SYNC_DESIGN.md` for the proposed external connector architecture.

## Implementation Notes

- The ingestion queue uses FastAPI BackgroundTasks with in-memory task status; it is a demonstration implementation, not a durable Celery/Redis queue.
- The database uses read-only SQLite connections and parameterized queries.
- External Google Drive, SharePoint, and Jira integrations are documented as a design and are not live integrations.
- Full RAGAS evaluation was affected by local evaluator timeouts; consult the report before interpreting its scores.
