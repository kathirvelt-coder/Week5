
import time

from app.rag.answer import answer_policy_question


QUESTIONS = [
    {
        "question": "How many casual leave days are provided annually?",
        "expected": "12 casual leave days per calendar year"
    },
    {
        "question": "What is the maximum number of consecutive casual leave days an employee can take?",
        "expected": "Up to five consecutive casual leave days"
    },
    {
        "question": "To whom should casual leave requests be submitted?",
        "expected": "The reporting manager"
    },
    {
        "question": "How should employees report workplace hazards or unsafe conditions?",
        "expected": "Report hazards, accidents, or unsafe conditions without delay"
    },
    {
        "question": "What is the company's password-sharing rule?",
        "expected": "Employees must not share passwords"
    }
]


def evaluate_mode(use_reranker):
    mode = "ON" if use_reranker else "OFF"

    print("\n" + "=" * 65)
    print(f" RERANKER {mode}")
    print("=" * 65)

    total_start = time.perf_counter()

    results = []

    for index, item in enumerate(QUESTIONS, start=1):
        question = item["question"]

        print(f"\nQUESTION {index}: {question}")

        start = time.perf_counter()

        result = answer_policy_question(
            question,
            use_reranker=use_reranker
        )

        elapsed = time.perf_counter() - start

        print("\nANSWER:")
        print(result["answer"])

        print("\nEXPECTED KEY POINT:")
        print(item["expected"])

        print("\nSOURCES:")
        for source in result["sources"]:
            print(
                f"- {source['file_name']} "
                f"({source['page_or_section']})"
            )

        print(f"\nQuestion total time: {elapsed:.2f} seconds")

        results.append({
            "question": question,
            "answer": result["answer"],
            "sources": result["sources"],
            "latency": elapsed
        })

    total_elapsed = time.perf_counter() - total_start

    average_latency = total_elapsed / len(QUESTIONS)

    print("\n" + "-" * 65)
    print(f"Reranker {mode} total time: {total_elapsed:.2f} seconds")
    print(f"Reranker {mode} average time: {average_latency:.2f} seconds")
    print("-" * 65)

    return {
        "results": results,
        "total_time": total_elapsed,
        "average_latency": average_latency
    }


if __name__ == "__main__":
    print("ENTERPRISE RAG PIPELINE EVALUATION")
    print("Questions:", len(QUESTIONS))

    off_results = evaluate_mode(use_reranker=False)

    on_results = evaluate_mode(use_reranker=True)

    print("\n" + "=" * 65)
    print("FINAL LATENCY COMPARISON")
    print("=" * 65)

    print(
        f"Reranker OFF average: "
        f"{off_results['average_latency']:.2f} seconds"
    )

    print(
        f"Reranker ON average:  "
        f"{on_results['average_latency']:.2f} seconds"
    )

    print("\nEvaluation completed.")
    print("Review the answers and manually grade each one:")
    print("Correct / Partly correct / Wrong")
