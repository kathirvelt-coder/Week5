
from app.rag.retriever import (
    bm25_search,
    vector_search,
    hybrid_search
)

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

def check_hit(results, expected):
    """Check whether expected evidence appears in top 3."""

    expected = expected.lower()

    return any(
        expected in result["text"].lower()
        for result in results[:3]
    )

def main():

    total = len(QUESTIONS)

    bm25_hits = 0
    vector_hits = 0

    hybrid_hits = {
        weight: 0
        for weight in WEIGHTS
    }

    print("\n========== HYBRID SEARCH EVALUATION ==========\n")

    print(
        f"{'No.':<5}"
        f"{'BM25':<8}"
        f"{'Vector':<10}"
        f"{'0.25':<8}"
        f"{'0.50':<8}"
        f"{'0.75':<8}"
        f"Question"
    )

    print("-" * 120)

    for index, item in enumerate(QUESTIONS, start=1):

        question = item["question"]
        expected = item["expected"]

        # BM25 baseline
        bm25_results = bm25_search(question, k=3)

        # Vector baseline
        vector_results = vector_search(question, k=3)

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

        # Hybrid search with different weights
        for weight in WEIGHTS:

            results = hybrid_search(
                question,
                k=3,
                weight=weight
            )

            hit = check_hit(results, expected)

            if hit:
                hybrid_hits[weight] += 1

            row.append(
                f"{'Y' if hit else 'N':<8}"
            )

        row.append(question)

        print("".join(row))

    # ==========================================
    # RESULTS
    # ==========================================

    print("\n========== HIT RATE @ 3 ==========")

    print(
        f"BM25:   {bm25_hits}/{total} "
        f"({bm25_hits / total * 100:.1f}%)"
    )

    print(
        f"Vector: {vector_hits}/{total} "
        f"({vector_hits / total * 100:.1f}%)"
    )

    print("\n========== HYBRID SEARCH RESULTS ==========")

    for weight in WEIGHTS:

        hits = hybrid_hits[weight]

        print(
            f"Weight {weight:.2f}: "
            f"{hits}/{total} "
            f"({hits / total * 100:.1f}%)"
        )

    # ==========================================
    # BEST WEIGHT
    # ==========================================

    best_weight = max(
        WEIGHTS,
        key=lambda weight: hybrid_hits[weight]
    )

    best_hits = hybrid_hits[best_weight]

    print("\n========== BEST HYBRID WEIGHT ==========")

    print("Best weight:", best_weight)

    print(
        "Best hit rate:",
        f"{best_hits}/{total} "
        f"({best_hits / total * 100:.1f}%)"
    )

if __name__ == "__main__":
    main()