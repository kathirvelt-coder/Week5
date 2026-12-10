
import time

from app.rag.evaluate_search import QUESTIONS
from app.rag.retriever import hybrid_search
from app.rag.reranker import rerank_documents


def find_correct_rank(results, expected):
    """Return the 1-based rank of the expected evidence."""

    expected = expected.lower()

    for rank, result in enumerate(results, start=1):
        if expected in result["text"].lower():
            return rank

    return None


def main():

    before_ranks = []
    after_ranks = []
    latencies = []

    print("\n========== CROSS-ENCODER RERANKER EVALUATION ==========\n")

    print(
        f"{'No.':<5}"
        f"{'Before':<12}"
        f"{'After':<12}"
        f"{'Latency(ms)':<15}"
        f"Question"
    )

    print("-" * 120)

    # Warm up the Cross-Encoder before measuring latency
    rerank_documents(
        "What is the employee leave policy?",
        hybrid_search(
            "What is the employee leave policy?",
            k=20,
            weight=0.5
        ),
        top_k=5
    )

    for index, item in enumerate(QUESTIONS, start=1):

        question = item["question"]
        expected = item["expected"]

        # Retrieve top 20 hybrid candidates
        candidates = hybrid_search(
            question,
            k=20,
            weight=0.5
        )

        # Find correct rank before reranking
        before_rank = find_correct_rank(
            candidates,
            expected
        )

        # Measure Cross-Encoder inference time
        start_time = time.perf_counter()

        reranked = rerank_documents(
            question,
            candidates,
            top_k=5
        )

        latency_ms = (
            time.perf_counter() - start_time
        ) * 1000

        # Find correct rank after reranking
        after_rank = find_correct_rank(
            reranked,
            expected
        )

        if before_rank is not None:
            before_ranks.append(before_rank)

        if after_rank is not None:
            after_ranks.append(after_rank)

        latencies.append(latency_ms)

        before_display = (
            str(before_rank)
            if before_rank is not None
            else "Not found"
        )

        after_display = (
            str(after_rank)
            if after_rank is not None
            else "Not found"
        )

        print(
            f"{index:<5}"
            f"{before_display:<12}"
            f"{after_display:<12}"
            f"{latency_ms:<15.2f}"
            f"{question}"
        )

    # Evaluation summary
    print("\n========== EVALUATION SUMMARY ==========")

    print(
        "Correct evidence found before reranking:",
        f"{len(before_ranks)}/{len(QUESTIONS)}"
    )

    print(
        "Correct evidence found after reranking:",
        f"{len(after_ranks)}/{len(QUESTIONS)}"
    )

    if before_ranks:
        print(
            "Average rank before reranking:",
            round(sum(before_ranks) / len(before_ranks), 2)
        )

    if after_ranks:
        print(
            "Average rank after reranking:",
            round(sum(after_ranks) / len(after_ranks), 2)
        )

    if latencies:
        print(
            "Average Cross-Encoder latency:",
            f"{sum(latencies) / len(latencies):.2f} ms/question"
        )


if __name__ == "__main__":
    main()
