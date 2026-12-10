# Week 5 Day 4 – Enterprise RAG Evaluation Report

## Project Overview

**Project:** Enterprise Document RAG – Reranking and Configurable Retrieval

**Objective:** Improve enterprise document retrieval using Cross-Encoder reranking and build a configurable retrieval pipeline supporting BM25, vector search, and reranking.

---

## Task 1 – Cross-Encoder Reranker

### Implementation

Implemented a Cross-Encoder reranker using:

`cross-encoder/ms-marco-MiniLM-L-6-v2`

The retrieval pipeline:
1. Uses hybrid BM25 and vector search.
2. Retrieves the top 20 candidate documents.
3. Sends the candidates to the Cross-Encoder.
4. Ranks the candidates by relevance score.
5. Returns the top 5 documents.

### Bi-Encoder vs Cross-Encoder

- A Bi-Encoder encodes queries and documents separately, making it suitable for fast large-scale retrieval.
- A Cross-Encoder processes the query and document together to calculate a relevance score.
- Cross-Encoders can improve ranking quality but require more computation, so they are commonly applied to a smaller set of retrieved candidates.

### Reranker Benchmark

The benchmark used 10 questions and compared the rank of the relevant evidence before and after reranking.

| Metric | Before Reranking | After Reranking |
|---|---:|---:|
| Correct evidence found | 10/10 | 10/10 |
| Average evidence rank | 2.3 | 1.1 |
| Average reranker latency | – | 478.79 ms/question |

**Result:** Average evidence rank improved from 2.3 to 1.1, approximately a 52.2% improvement.

The reranker successfully moved relevant evidence closer to the top of the results. For one question, the correct evidence improved from rank 10 to rank 1.

### Reranker Latency

Average Cross-Encoder reranking latency was approximately 478.79 milliseconds per question in the benchmark.

This measures the reranking operation, not the complete RAG answer-generation pipeline.

---

## Task 2 – Configurable Retrieval Pipeline

### Configuration

The retrieval pipeline supports these configurable settings:

- `use_bm25`: Enable or disable BM25 retrieval.
- `use_vector`: Enable or disable vector retrieval.
- `use_reranker`: Enable or disable Cross-Encoder reranking.
- `top_k`: Number of final documents returned.
- `candidate_k`: Number of candidate documents retrieved before reranking.
- `chunk_size`: Document chunk size.
- `chunk_overlap`: Overlap between document chunks.
- `hybrid_weight`: Weight used in hybrid retrieval.

Configuration is stored in `config.yaml`.

### Final Configuration

```yaml
retrieval:
  use_bm25: true
  use_vector: true
  use_reranker: true

  top_k: 5
  candidate_k: 20

  chunk_size: 1000
  chunk_overlap: 150

  hybrid_weight: 0.5

reranker:
  model: cross-encoder/ms-marco-MiniLM-L-6-v2
```

### Retrieval Configuration Tests

The following configurations were tested successfully:

| BM25 | Vector | Reranker | Result |
|---|---|---|---|
| ON | ON | ON | Hybrid + Cross-Encoder |
| ON | ON | OFF | Hybrid retrieval |
| ON | OFF | OFF | BM25 retrieval |
| OFF | ON | OFF | Vector retrieval |

The pipeline returned the configured top 5 results in each test.

### End-to-End Evaluation

Five questions were tested with reranking disabled and enabled.

| Question | Reranker OFF | Reranker ON |
|---|---|---|
| Annual casual leave days | Correct | Correct |
| Maximum consecutive casual leave | Correct | Correct |
| Leave request recipient | Correct | Correct |
| Reporting workplace hazards | Partly correct | Partly correct |
| Password-sharing rule | Wrong / not found | Correct |

**Manual evaluation:**

- Reranker OFF: 3 correct, 1 partly correct, 1 wrong.
- Reranker ON: 4 correct, 1 partly correct, 0 wrong.

The workplace hazards answers correctly mentioned reporting hazards without delay, but also added a manager or HR contact instruction. That additional detail should be checked against the source document before treating the answer as fully correct.

### End-to-End Latency Comparison

| Metric | Reranker OFF | Reranker ON |
|---|---:|---:|
| Total time | 189.98 seconds | 96.31 seconds |
| Average time per question | 38.00 seconds | 19.26 seconds |

The observed average latency was approximately 49.3% lower in the reranker ON run.

**Important:** These timings measure the complete retrieval and Ollama answer-generation process. They can vary due to model warm-up, caching, system load, and generation time. This result does not mean that Cross-Encoder reranking itself makes retrieval faster.

### Quality Improvement

The password-sharing question demonstrated a clear improvement:

- Without reranking, the system did not find the password-sharing rule.
- With reranking, it retrieved `large_policy.pdf`, Page 18, and generated the expected answer.

This demonstrates how reranking can improve the ordering of relevant evidence and help the RAG system answer questions more accurately.

---

## Why This Final Configuration Was Selected

The final configuration enables BM25, vector search, and Cross-Encoder reranking.

- BM25 supports keyword-based retrieval.
- Vector search retrieves semantically related content.
- Hybrid retrieval combines both retrieval methods.
- Cross-Encoder reranking improves the relevance ordering of retrieved candidates.
- Retrieving 20 candidates and returning the top 5 balances candidate coverage and final context size.

This configuration performed well in the five-question manual evaluation and is selected as the final configuration for the project.

---

## Conclusion

Week 5 Day 4 implemented and evaluated a configurable enterprise RAG retrieval pipeline.

The completed work includes:

1. Cross-Encoder reranker implementation.
2. Before-and-after ranking benchmark using 10 questions.
3. Configurable BM25 and vector retrieval.
4. Configurable Cross-Encoder reranking.
5. YAML-based retrieval configuration.
6. Five-question end-to-end comparison with reranking ON and OFF.
7. Manual answer-quality evaluation.
8. Latency measurements and final configuration selection.

**Final status:** Task 1 and Task 2 implementations and evaluations completed. Final project verification, documentation review, and Git submission remain.