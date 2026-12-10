
import json
import sys
from pathlib import Path

from datasets import Dataset
from ragas import evaluate
from ragas.metrics import (
    faithfulness,
    answer_relevancy,
    context_precision,
    context_recall
)
from ragas.llms import LangchainLLMWrapper
from ragas.embeddings import LangchainEmbeddingsWrapper
from ragas.run_config import RunConfig

from langchain_ollama import ChatOllama
from langchain_huggingface import HuggingFaceEmbeddings


ROOT = Path(__file__).resolve().parents[1]
RESULTS_DIR = ROOT / "day5" / "results"

JUDGE_MODEL = "qwen2.5:3b"
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"


def run_evaluation(variant, limit=None):

    input_file = RESULTS_DIR / f"{variant}_results.json"

    if not input_file.exists():
        raise FileNotFoundError(
            f"Results file not found: {input_file}"
        )

    with input_file.open("r", encoding="utf-8") as file:
        records = json.load(file)

    if limit is not None:
        records = records[:limit]

    if not records:
        raise ValueError("No evaluation records found.")

    dataset = Dataset.from_list([
        {
            "question": item["question"],
            "answer": item["answer"],
            "contexts": item["contexts"],
            "ground_truth": item["ground_truth"]
        }
        for item in records
    ])

    print("\n===================================")
    print("RAGAS EVALUATION:", variant)
    print("Questions:", len(records))
    print("Judge:", JUDGE_MODEL)
    print("===================================")

    judge_llm = ChatOllama(
        model=JUDGE_MODEL,
        base_url="http://localhost:11434",
        temperature=0,
        timeout=600
    )

    embedding_model = HuggingFaceEmbeddings(
        model_name=EMBEDDING_MODEL
    )

    llm_wrapper = LangchainLLMWrapper(judge_llm)
    embedding_wrapper = LangchainEmbeddingsWrapper(
        embedding_model
    )

    run_config = RunConfig(
        timeout=600,
        max_retries=2,
        max_wait=30,
        max_workers=1
    )

    result = evaluate(
        dataset=dataset,
        metrics=[
            faithfulness,
            answer_relevancy,
            context_precision,
            context_recall
        ],
        llm=llm_wrapper,
        embeddings=embedding_wrapper,
        run_config=run_config,
        raise_exceptions=False
    )

    scores = result.to_pandas()

    print("\n========== PER-QUESTION SCORES ==========")
    print(scores.to_string(index=False))

    suffix = f"_{limit}" if limit is not None else ""
    output_file = (
        RESULTS_DIR /
        f"{variant}_scores{suffix}.json"
    )

    scores.to_json(
        output_file,
        orient="records",
        indent=2
    )

    print("\n========== AVERAGE METRICS ==========")

    metrics = [
        "faithfulness",
        "answer_relevancy",
        "context_precision",
        "context_recall"
    ]

    for metric in metrics:
        if metric in scores.columns:
            average = scores[metric].mean()

            if average != average:
                print(f"{metric}: Not available")
            else:
                print(f"{metric}: {average:.4f}")

    print("\nScores saved:", output_file)

    return scores


if __name__ == "__main__":

    if len(sys.argv) < 2:
        print(
            "Usage: python -m day5.run_variant_ragas "
            "variant_a [limit]"
        )
        sys.exit(1)

    variant = sys.argv[1]

    limit = (
        int(sys.argv[2])
        if len(sys.argv) > 2
        else None
    )

    run_evaluation(variant, limit)
