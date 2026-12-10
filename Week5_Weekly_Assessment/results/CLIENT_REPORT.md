# Enterprise HR Assistant – Client Evaluation Report

## 1. Project Overview

The Enterprise HR Assistant provides secure access to company HR policies, employee handbook information, and structured HR records.

The solution combines multi-format document ingestion, hybrid search, reranking, role-based access control, and approved database tools.

## 2. Document Ingestion

The ingestion pipeline supports PDF, DOCX, and XLSX documents.

- PDF text extraction with OCR fallback for scanned pages.
- DOCX paragraph and table extraction.
- Excel extraction across multiple sheets.
- SHA-based content hashing to detect changes.
- Metadata tracking, including source, page or section, roles, and synchronization timestamps.
- Background ingestion API using FastAPI BackgroundTasks.

**Incremental ingestion test results:**

| Test | Result |
|---|---|
| Initial ingestion | 4 files processed |
| Second ingestion | 4 unchanged files skipped |
| Third ingestion | 1 changed file reprocessed; 3 skipped |

## 3. Search and Retrieval Evaluation

Four retrieval approaches were compared using a 10-question test set.

| Retrieval approach | Hit Rate@3 |
|---|---:|
| BM25 | 50% |
| Vector search | 50% |
| Hybrid search (weight 0.50) | 60% |
| Hybrid + reranking | 60% |

Hybrid retrieval combines keyword and semantic search using Reciprocal Rank Fusion (RRF). CrossEncoder reranking selects the most relevant results from the retrieved candidates.

**Decision:** Hybrid search with weight 0.50 achieved the best observed hit rate. Reranking retained the same measured hit rate in this test, so further evaluation is recommended before claiming an improvement.

Note: The test set includes some structured employee-data questions that are better answered through SQL tools than document retrieval. This limits the interpretation of the retrieval comparison.

## 4. Enterprise Security and Database Tools

The application uses approved, parameterized, read-only SQLite queries for structured HR information.

Implemented tools include:

- `get_leave_balance(emp_id)`
- `count_employees(department)`

The router directs policy questions to RAG, employee-data questions to database tools, and mixed questions to both.

Security tests verified role-based document filtering, rejection of invalid roles, SQL injection resistance, and blocking of destructive SQL operations.

## 5. Evaluation and Generation Improvements

A golden dataset of 15 questions was prepared, including 3 unanswerable questions.

Two RAG configurations were evaluated:

- Configuration A: top_k = 3
- Configuration B: top_k = 5

The local Ollama-based RAGAS evaluation experienced evaluator timeouts. Some metrics did not produce valid scores, so the available averages are incomplete and should not be treated as a final quality benchmark.

A targeted generation fix was tested successfully for password-sharing policy, maternity-leave information, and unspecified salary-payment dates.

## 6. Understanding Key Quality Metrics

- **Faithfulness:** Measures whether the generated answer is supported by retrieved context.
- **Context Precision:** Measures how relevant the retrieved context is to the question.
- **Context Recall:** Measures whether the retrieval process found the information needed to answer.
- **Answer Relevancy:** Measures how closely the generated answer addresses the user's question.

Higher scores generally indicate better performance, but these metrics should be interpreted together.

## 7. Client Recommendation

The current implementation demonstrates the core enterprise assistant workflow, including ingestion, hybrid retrieval, reranking, database access, and role-based security.

Recommended next improvements:

1. Run a complete RAGAS evaluation with reliable evaluator execution.
2. Expand the retrieval test set with more policy-focused questions.
3. Implement production connector integrations for Google Drive, SharePoint, and Jira.
4. Replace the in-memory background task store with Celery and Redis.
5. Use a production database with a dedicated read-only account.

## 8. Conclusion

The assessment demonstrates a working foundation for an enterprise HR assistant. The ingestion and security tests passed, and hybrid retrieval achieved a 60% hit rate on the current 10-question test set.

Further evaluation and production hardening are required before deployment in a real enterprise environment.