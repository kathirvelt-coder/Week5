
import os
import json

from app.rag.retriever import (
    bm25_search,
    vector_search,
    hybrid_search
)

from app.rag.reranker import rerank_documents


QUESTIONS = [
    {
        "question": "How many casual leave days are provided annually?",
        "expected": "12 casual leave days"
    },
    {
        "question": "What are the standard office working hours?",
        "expected": "9:00 AM to 5:00 PM"
    },
    {
        "question": "What is the maximum consecutive casual leave allowed?",
        "expected": "five consecutive casual leave days"
    },
    {
        "question": "Who is employee ID 101?",
        "expected": "Arun Kumar"
    },
    {
        "question": "How many casual leave days remain for employee 101?",
        "expected": "Remaining Days: 8"
    },
    {
        "question": "Which department does Priya Sharma work in?",
        "expected": "Department: HR"
    },
    {
        "question": "What is the password-sharing rule?",
        "expected": "Passwords must not be shared"
    },
    {
        "question": "Who must approve remote work arrangements?",
        "expected": "approved by the employee's manager"
    },
    {
        "question": "What is employee 104's designation?",
        "expected": "Senior Developer"
    },
    {
        "question": "How many annual leave days remain for employee 108?",
        "expected": "Remaining Days: 8"
    }
]

WEIGHTS = [0.25, 0.50, 0.75]

# Evaluation includes HR records, so use the authorized HR role.
EVALUATION_ROLE = "hr"


def check_hit(results, expected):
    """Check whether expected evidence appears in the top 3."""

    expected = expected.lower()

    return any(
        expected in result["text"].lower()
        for result in results[:3]
    )


def calculate_rate(hits, total):
    """Calculate hit rate percentage."""

    return round((hits / total) * 100, 2) if total else 0.0


def main():

    total = len(QUESTIONS)

    bm25_hits = 0
    vector_hits = 0

    hybrid_hits = {
        weight: 0
        for weight in WEIGHTS
    }

    evaluation_details = []

    print("\n========== HYBRID SEARCH EVALUATION ==========")
    print("Evaluation role:", EVALUATION_ROLE)

    print(
        f"\n{'No.':<5}"
        f"{'BM25':<8}"
        f"{'Vector':<10}"
        f"{'0.25':<8}"
        f"{'0.50':<8}"
        f"{'0.75':<8}"
        f"Question"
    )

    print("-" * 130)

    # ==========================================
    # BM25, VECTOR AND HYBRID EVALUATION
    # ==========================================

    for index, item in enumerate(QUESTIONS, start=1):

        question = item["question"]
        expected = item["expected"]

        bm25_results = bm25_search(
            question,
            k=3,
            role=EVALUATION_ROLE
        )

        vector_results = vector_search(
            question,
            k=3,
            role=EVALUATION_ROLE
        )

        bm25_hit = check_hit(bm25_results, expected)
        vector_hit = check_hit(vector_results, expected)

        if bm25_hit:
            bm25_hits += 1

        if vector_hit:
            vector_hits += 1

        row = [
            f"{index:<5}",
            f"{'Y' if bm25_hit else 'N':<8}",
            f"{'Y' if vector_hit else 'N':<10}"
        ]

        question_detail = {
            "question": question,
            "expected": expected,
            "bm25_hit": bm25_hit,
            "vector_hit": vector_hit,
            "hybrid": {}
        }

        for weight in WEIGHTS:

            results = hybrid_search(
                question,
                k=3,
                weight=weight,
                role=EVALUATION_ROLE
            )

            hit = check_hit(results, expected)

            if hit:
                hybrid_hits[weight] += 1

            question_detail["hybrid"][str(weight)] = hit

            row.append(
                f"{'Y' if hit else 'N':<8}"
            )

        row.append(question)

        print("".join(row))

        evaluation_details.append(question_detail)

    # ==========================================
    # BASELINE RESULTS
    # ==========================================

    print("\n========== BASELINE HIT RATE @ 3 ==========")

    print(
        f"BM25:   {bm25_hits}/{total} "
        f"({calculate_rate(bm25_hits, total)}%)"
    )

    print(
        f"Vector: {vector_hits}/{total} "
        f"({calculate_rate(vector_hits, total)}%)"
    )

    # ==========================================
    # HYBRID RESULTS
    # ==========================================

    print("\n========== HYBRID SEARCH RESULTS ==========")

    for weight in WEIGHTS:

        hits = hybrid_hits[weight]

        print(
            f"Weight {weight:.2f}: "
            f"{hits}/{total} "
            f"({calculate_rate(hits, total)}%)"
        )

    best_weight = max(
        WEIGHTS,
        key=lambda weight: hybrid_hits[weight]
    )

    print("\nBest hybrid weight:", best_weight)

    # ==========================================
    # HYBRID + RERANKER EVALUATION
    # ==========================================

    print("\n========== HYBRID + RERANKER EVALUATION ==========")

    reranked_hits = 0

    for item in QUESTIONS:

        question = item["question"]
        expected = item["expected"]

        candidates = hybrid_search(
            question,
            k=20,
            weight=best_weight,
            role=EVALUATION_ROLE
        )

        reranked_results = rerank_documents(
            question,
            candidates,
            top_k=3
        )

        hit = check_hit(reranked_results, expected)

        if hit:
            reranked_hits += 1

        print(
            ("PASS" if hit else "MISS")
            + " | "
            + question
        )

    print("\n========== FINAL COMPARISON ==========")

    comparison = {
        "BM25": bm25_hits,
        "Vector": vector_hits,
        "Hybrid": hybrid_hits[best_weight],
        "Hybrid + Reranker": reranked_hits
    }

    for name, hits in comparison.items():

        print(
            f"{name:<22}: "
            f"{hits}/{total} "
            f"({calculate_rate(hits, total)}%)"
        )

    # ==========================================
    # SAVE RESULTS
    # ==========================================

    os.makedirs("results", exist_ok=True)

    output = {
        "evaluation_role": EVALUATION_ROLE,
        "total_questions": total,
        "best_hybrid_weight": best_weight,
        "comparison": {
            name: {
                "hits": hits,
                "total": total,
                "hit_rate_percent": calculate_rate(hits, total)
            }
            for name, hits in comparison.items()
        },
        "hybrid_weights": {
            str(weight): {
                "hits": hybrid_hits[weight],
                "total": total,
                "hit_rate_percent": calculate_rate(
                    hybrid_hits[weight],
                    total
                )
            }
            for weight in WEIGHTS
        },
        "question_details": evaluation_details
    }

    output_path = "results/search_evaluation.json"

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(output, file, indent=4)

    print("\nResults saved to:", output_path)


if __name__ == "__main__":
    main()
