# Week 5 Day 5 – Client Presentation
## Enterprise Policy Assistant: RAG Experiment

**Duration:** Approximately 5 minutes

### Slide 1 – Objective

Good morning.

Today, I will present our RAG experiment for an enterprise policy assistant.

Our objective was to identify a reliable retrieval configuration that can answer employee questions using company policy documents while avoiding unsupported answers.

We compared three configurations.

### Slide 2 – Three Configurations

**Variant A – Vector Search**
- Chunk size: 256
- Vector retrieval only.

**Variant B – Hybrid Retrieval**
- Chunk size: 512
- Combines vector search and BM25 keyword search.

**Variant C – Hybrid Retrieval with Reranking**
- Chunk size: 512
- Combines vector search, BM25, and CrossEncoder reranking.

All three configurations use the same embedding model: all-MiniLM-L6-v2.

We generated answers for 30 golden questions per configuration.

### Slide 3 – Evaluation Results

We used four RAGAS metrics:
- Faithfulness
- Answer relevancy
- Context precision
- Context recall

In our preliminary five-question evaluation, Variant C achieved:
- Faithfulness: 1.00
- Answer relevancy: 0.8201
- Context precision: 1.00
- Context recall: 1.00

Variant C is our provisional recommendation.

These scores are based on five questions per configuration, not the full 30-question RAGAS evaluation.

### Slide 4 – Failure Analysis

We identified two important failures.

For the attendance question, the assistant responded "I don't know", even though the policy clearly prohibited recording attendance for another person.

For the password question, it also responded "I don't know", even though the policy clearly prohibited password sharing.

The retriever found the correct context in both cases. The issue was in answer generation.

We improved the generation prompt to recognize negative policy statements such as "must not" and "should not".

After rerunning both questions, the assistant answered them correctly.

### Slide 5 – Recommendation and Next Steps

We recommend Variant C provisionally because it achieved the strongest preliminary faithfulness score while maintaining perfect context precision and recall in the sample.

Next steps include:
- Complete the full 30-question RAGAS evaluation.
- Validate answers with human reviewers.
- Improve response latency.
- Expand the golden dataset.
- Monitor unsupported questions and incorrect answers.

### Questions and Answers

**Q: Can we trust the assistant?**

It can provide useful answers when the correct information is available in the documents. However, the preliminary evaluation is not enough to guarantee production reliability. We need full-dataset evaluation and human validation.

**Q: What happens if the assistant is wrong?**

We should provide source references so users can verify answers. We should also log incorrect responses, collect feedback, and improve retrieval and generation.

**Closing**

To conclude, our experiment shows that hybrid retrieval with reranking is a promising configuration. We also demonstrated that generation prompt improvements can fix failures even when retrieval is already successful.

Thank you.
