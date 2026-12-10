# Week 5 Day 5 – RAG Experiment Log

## Experiment 1 – Variant A: Vector Only

- Date: 10 December 2026
- Chunk size: 256
- Chunk overlap: 50
- Retrieval: Vector only
- Embedding model: all-MiniLM-L6-v2
- Questions evaluated: 30 generated answers; 5 RAGAS evaluation questions
- Faithfulness: 0.7600
- Answer relevancy: 0.7165
- Context precision: 0.9167
- Context recall: 1.0000
- Decision: Baseline configuration. Further improvement needed in answer relevancy and retrieval precision.

## Experiment 2 – Variant B: Hybrid Retrieval

- Date: 10 December 2026
- Chunk size: 512
- Chunk overlap: 100
- Retrieval: BM25 + vector search
- Embedding model: all-MiniLM-L6-v2
- Questions evaluated: 30 generated answers; 5 RAGAS evaluation questions
- Faithfulness: 0.6000
- Answer relevancy: 0.8229
- Context precision: 1.0000
- Context recall: 1.0000
- Decision: Improved answer relevancy and context precision in the sample, but faithfulness was lower than Variant A. One evaluation parsing error and a NaN result require caution.

## Experiment 3 – Variant C: Hybrid + Reranker

- Date: 10 December 2026
- Chunk size: 512
- Chunk overlap: 100
- Retrieval: BM25 + vector search + CrossEncoder reranking
- Embedding model: all-MiniLM-L6-v2
- Questions evaluated: 30 generated answers; 5 RAGAS evaluation questions
- Faithfulness: 1.0000
- Answer relevancy: 0.8201
- Context precision: 1.0000
- Context recall: 1.0000
- Decision: Best preliminary configuration based on the five-question RAGAS sample.

## Experiment 4 – Generation Prompt Improvement

- Date: 10 December 2026
- Configuration: Variant C retrieval unchanged; generation prompt improved.
- Change: Explicitly instructed the LLM to answer when policy rules are present, including negative statements such as "must not" and "should not".
- Questions rerun: Q6, Q9 and Q10.
- Q6: Changed from "I don't know" to the correct attendance rule.
- Q9: Changed from "I don't know" to the correct password-sharing rule.
- Q10: Remained correct, with some unnecessary additional details.
- Decision: Prompt improvement fixed both identified generation failures without rebuilding the retrieval index.

## Important Evaluation Limitation

The RAGAS scores above are preliminary results based on five questions per variant, not the full 30-question dataset. The 30 generated answers per variant were completed, but full 30-question RAGAS evaluation was not completed due to evaluation runtime.

## Learning

Hybrid retrieval improves the range of retrieved evidence, while reranking can improve the relevance of selected context. Even when retrieval succeeds, the LLM may fail to interpret explicit negative policy statements. A more precise generation prompt can address this failure without rebuilding the index.
## Environment and Model Versions

### Models
- Embedding model: sentence-transformers/all-MiniLM-L6-v2
- Reranker model: cross-encoder/ms-marco-MiniLM-L-6-v2
- Local LLM: qwen2.5:3b (Ollama)

### Python Packages
- sentence-transformers: 6.3.0
- transformers: 5.23.0
- chromadb: 1.5.9
- rank-bm25: 0.2.2
- ragas: 0.3.9
- langchain-ollama: 1.2.0
- langchain-huggingface: 1.3.0
- langchain-core: 1.9.2
- ollama: 0.6.3
- fastapi: 0.165.0
- pydantic: 2.14.3
- matplotlib: 3.11.2
- numpy: 2.5.5

### Evaluation Note
RAGAS comparison used 5 questions per variant.
The 30-question answer-generation runs were completed separately.
The RAGAS scores are preliminary and should not be presented as
30-question evaluation results.