# Client Report: Enterprise Policy Assistant – RAG Experiment

**Date:** 10 December 2026

## 1. Executive Summary

We evaluated three Retrieval-Augmented Generation (RAG) configurations for an enterprise policy assistant. The objective was to identify a configuration that retrieves relevant company policy information and generates accurate, grounded answers.

The experiment compared vector search, hybrid retrieval, and hybrid retrieval with reranking.

Based on a preliminary five-question RAGAS evaluation, Variant C (hybrid retrieval with reranking) achieved the strongest faithfulness score while maintaining perfect context precision and context recall.

**Recommendation:** Use Variant C as the provisional configuration, subject to further evaluation on the complete 30-question dataset.

## 2. What the Evaluation Metrics Mean

- **Faithfulness:** Measures whether the generated answer is supported by the retrieved documents. A score of 1.0 means the evaluator found the answer fully supported in this sample.
- **Answer relevancy:** Measures how well the generated answer addresses the user's question.
- **Context precision:** Measures whether retrieved information is relevant to the question.
- **Context recall:** Measures whether the retrieved context contains the information needed to answer the question.

A faithfulness score of 0.90 indicates strong support from retrieved evidence according to the evaluation method. It does not guarantee that nine out of every ten real-world answers will be correct.

## 3. Experiment Results

| Metric | Variant A | Variant B | Variant C |
|---|---:|---:|---:|
| Faithfulness | 0.7600 | 0.6000 | 1.0000 |
| Answer relevancy | 0.7165 | 0.8229 | 0.8201 |
| Context precision | 0.9167 | 1.0000 | 1.0000 |
| Context recall | 1.0000 | 1.0000 | 1.0000 |

**Evaluation scope:** Five RAGAS questions per variant. These are preliminary scores, not final full-dataset scores. Variant B had one evaluation parsing error and a NaN result, so its averages require caution.

The comparison chart is available at `day5/results/preliminary_ragas_comparison.png`.

## 4. Recommended Configuration

Variant C combines:
- 512-character chunks.
- 100-character overlap.
- Vector retrieval.
- BM25 keyword retrieval.
- CrossEncoder reranking.
- all-MiniLM-L6-v2 embeddings.

Hybrid retrieval combines semantic similarity with keyword matching. Reranking then prioritizes the most relevant retrieved passages.

This configuration achieved the strongest preliminary faithfulness score in our experiment.

## 5. Failure Analysis and Improvement

Two generation failures were identified:

1. The assistant responded "I don't know" when asked whether employees could record attendance for another person.
2. The assistant responded "I don't know" when asked whether employees could share passwords.

In both cases, the correct policy statements were present in the retrieved context. Therefore, these were generation failures rather than retrieval failures.

We improved the generation prompt to explicitly recognize negative policy statements such as "must not" and "should not".

After rerunning the questions:
- The attendance question was answered correctly.
- The password-sharing question was answered correctly.

Both identified failures were fixed in the targeted rerun.

## 6. Cost and Infrastructure Considerations

The experiment uses the locally hosted Qwen2.5 3B model through Ollama. Therefore, there are no external LLM API token charges.

Actual operating costs depend on:
- Electricity consumed during inference.
- CPU/GPU usage and hardware.
- Embedding and reranking computation.
- Infrastructure and maintenance.

The experiment did not measure energy consumption or assign an infrastructure cost. Therefore, a numerical cost per 1,000 questions cannot be reported reliably.

Variant C requires additional computation for