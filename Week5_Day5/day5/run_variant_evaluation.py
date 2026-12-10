
import json
import sys
import time
from pathlib import Path

from sentence_transformers import SentenceTransformer

from app.llm import chat_with_ollama
from app.evaluation.run_dataset import (
    run_csv_question,
    run_sql_question
)

from day5.experiment_config import (
    EMBEDDING_MODEL,
    TOP_K,
    CANDIDATE_K,
    VARIANTS
)

from day5.experiment_retriever import ExperimentRetriever


ROOT = Path(__file__).resolve().parents[1]
DATASET = ROOT / "data" / "golden_30.jsonl"
RESULTS_DIR = ROOT / "day5" / "results"


def answer_with_variant(question, retriever):
    """Answer a policy question using the selected Day5 index."""

    retrieved = retriever.retrieve(
        question,
        top_k=TOP_K,
        candidate_k=CANDIDATE_K
    )

    if not retrieved:
        return {
            "answer": "I don't know",
            "contexts": [],
            "sources": []
        }

    contexts = []
    sources = []

    for item in retrieved:
        metadata = item.get("metadata", {})

        file_name = metadata.get("file_name", "unknown")
        page = metadata.get("page_or_section", "unknown")

        contexts.append(
            f"Source: {file_name}, Page/Section: {page}\n"
            f"{item['text']}"
        )

        source = {
            "file_name": file_name,
            "page_or_section": page
        }

        if source not in sources:
            sources.append(source)

    context = "\n\n".join(contexts)

    messages = [
        {
            "role": "system",
            "content": (
                "You are an accurate company policy assistant. "
                "Answer using only the supplied context. "
                "Read the entire context carefully before answering. "
                "If the context explicitly states a rule, answer it directly, "
                "including rules expressed using negative words such as "
                "'must not', 'should not', or 'prohibited'. "
                "Do not say 'I don't know' when the answer is clearly present. "
                "If the context does not contain the answer, respond exactly: "
                "'I don't know.' "
                "Keep answers concise and do not add unrelated information."
            )
        },
        {
            "role": "user",
            "content": (
                f"Question: {question}\n\n"
                f"Document context:\n{context}\n\n"
                "Answer using only this context."
            )
        }
    ]

    response = chat_with_ollama(messages)
    answer = response.get("content", "").strip()

    return {
        "answer": answer or "I don't know",
        "contexts": contexts,
        "sources": sources
    }


def run_variant(variant_key):
    """Evaluate all 30 golden questions for one variant."""

    if variant_key not in VARIANTS:
        raise ValueError(
            f"Unknown variant: {variant_key}. "
            f"Choose from: {', '.join(VARIANTS)}"
        )

    config = VARIANTS[variant_key]

    print("\n========================================")
    print(config["name"])
    print("========================================")

    print("\nLoading embedding model:", EMBEDDING_MODEL)

    embedding_model = SentenceTransformer(EMBEDDING_MODEL)

    # Open the existing index without deleting it.
    retriever = ExperimentRetriever(
        variant_name=variant_key,
        chunk_size=config["chunk_size"],
        overlap=config["overlap"],
        use_bm25=config["use_bm25"],
        use_reranker=config["use_reranker"],
        embedding_model=embedding_model,
        reset_index=False
    )

    pdf_data = retriever.collection.get(
        where={"source_type": "pdf"},
        include=["metadatas"]
    )

    print("PDF chunks available:", len(pdf_data["ids"]))

    if not pdf_data["ids"]:
        raise RuntimeError(
            "No PDF chunks found in this variant index."
        )

    with DATASET.open("r", encoding="utf-8") as file:
        questions = [
            json.loads(line)
            for line in file
            if line.strip()
        ]

    results = []

    # Run only the three failed/improvable policy questions.
    selected_questions = [6, 9, 10]

    for question_number in selected_questions:
        item = questions[question_number - 1]

        question = item["question"]
        source = item["source"]

        print(f"\n[Question {question_number}] {question}")

        start_time = time.perf_counter()

        response = answer_with_variant(
            question,
            retriever
        )

        answer = response["answer"]
        contexts = response["contexts"]
        sources = response["sources"]

        elapsed = time.perf_counter() - start_time

        record = {
            "question_number": question_number,
            "question": question,
            "answer": answer,
            "contexts": contexts if contexts else [
                "No relevant context retrieved."
            ],
            "ground_truth": item["ground_truth"],
            "source": source,
            "page": item["page"],
            "sources": sources,
            "response_time_seconds": round(elapsed, 4),
            "prompt_version": "improved_generation_prompt"
        }

        results.append(record)

        print("Answer:", answer)
        print("Expected:", item["ground_truth"])
        print("Response time:", round(elapsed, 2), "seconds")

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    output_file = RESULTS_DIR / (
        f"{variant_key}_failure_fix_results.json"
    )

    with output_file.open("w", encoding="utf-8") as file:
        json.dump(
            results,
            file,
            indent=2,
            ensure_ascii=False
        )

    print("\n========================================")
    print("FAILURE-FIX EVALUATION COMPLETED")
    print("Variant:", variant_key)
    print("Questions rerun:", len(results))
    print("Saved:", output_file)
    print("========================================")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(
            "Usage: python -m day5.run_variant_evaluation "
            "variant_c"
        )
        sys.exit(1)

    run_variant(sys.argv[1])
