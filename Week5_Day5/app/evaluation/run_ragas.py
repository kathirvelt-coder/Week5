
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

ROOT = Path(__file__).resolve().parents[2]
INPUT = ROOT / "data" / "ragas_results.json"
OUTPUT = ROOT / "data" / "ragas_scores.json"

# Local Ollama judge model
judge_llm = ChatOllama(
    model="qwen2.5:3b",
    base_url="http://localhost:11434",
    temperature=0,
    timeout=600
)

# Embedding model
embedding_model = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

llm_wrapper = LangchainLLMWrapper(judge_llm)
embedding_wrapper = LangchainEmbeddingsWrapper(embedding_model)


def run_evaluation(limit=None):

    with INPUT.open("r", encoding="utf-8") as file:
        records = json.load(file)

    if not records:
        raise ValueError("No evaluation records found.")

    if limit is not None:
        records = records[:limit]

    dataset = Dataset.from_list([
        {
            "question": item["question"],
            "answer": item["answer"],
            "contexts": item["contexts"],
            "ground_truth": item["ground_truth"]
        }
        for item in records
    ])

    metrics = [
        faithfulness,
        answer_relevancy,
        context_precision,
        context_recall
    ]

    # Reduce concurrency for local Ollama
    run_config = RunConfig(
        timeout=600,
        max_retries=2,
        max_wait=30,
        max_workers=1
    )

    print("\nStarting RAGAS evaluation...")
    print("Questions:", len(records))
    print("Judge model: qwen2.5:3b")
    print("Workers: 1")
    print("Timeout: 600 seconds")

    result = evaluate(
        dataset=dataset,
        metrics=metrics,
        llm=llm_wrapper,
        embeddings=embedding_wrapper,
        run_config=run_config,
        raise_exceptions=False
    )

    print("\n========== RAGAS RESULTS ==========")

    scores = result.to_pandas()
    print(scores.to_string(index=False))

    if limit is not None:
        output_file = ROOT / "data" / f"ragas_scores_{limit}.json"
    else:
        output_file = OUTPUT

    scores.to_json(
        output_file,
        orient="records",
        indent=2
    )

    print("\nPer-question scores saved:", output_file)

    print("\n========== AVERAGE METRICS ==========")

    for metric in [
        "faithfulness",
        "answer_relevancy",
        "context_precision",
        "context_recall"
    ]:
        if metric in scores.columns:
            average = scores[metric].mean()
            if average != average:
                print(f"{metric}: Not available (NaN)")
            else:
                print(f"{metric}: {average:.4f}")

    return result


if __name__ == "__main__":
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else None
    run_evaluation(limit)
