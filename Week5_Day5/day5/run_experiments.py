
import json
import time
from pathlib import Path

from sentence_transformers import SentenceTransformer

from day5.experiment_config import (
    EMBEDDING_MODEL,
    VARIANTS
)
from day5.experiment_retriever import ExperimentRetriever


ROOT = Path(__file__).resolve().parents[1]
RESULTS_DIR = ROOT / "day5" / "results"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

INDEX_RESULTS_FILE = RESULTS_DIR / "index_results.json"


def main():

    print("\n====================================")
    print("       DAY 5 EXPERIMENT RUNNER")
    print("====================================")

    print("\nLoading embedding model:", EMBEDDING_MODEL)

    embedding_model = SentenceTransformer(
        EMBEDDING_MODEL
    )

    all_results = []

    for variant_id, config in VARIANTS.items():

        print("\n------------------------------------")
        print(config["name"])
        print("------------------------------------")

        start_time = time.perf_counter()

        retriever = ExperimentRetriever(
            variant_name=variant_id,
            chunk_size=config["chunk_size"],
            overlap=config["overlap"],
            use_bm25=config["use_bm25"],
            use_reranker=config["use_reranker"],
            embedding_model=embedding_model
        )

        retriever.build_index()

        elapsed_time = time.perf_counter() - start_time

        result = {
            "variant_id": variant_id,
            "variant_name": config["name"],
            "chunk_size": config["chunk_size"],
            "overlap": config["overlap"],
            "use_bm25": config["use_bm25"],
            "use_reranker": config["use_reranker"],
            "embedding_model": EMBEDDING_MODEL,
            "total_chunks": retriever.collection.count(),
            "indexing_time_seconds": round(elapsed_time, 2),
            "index_path": str(retriever.db_path)
        }

        all_results.append(result)

        print("\nIndexing time:", round(elapsed_time, 2), "seconds")

    with INDEX_RESULTS_FILE.open(
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(
            all_results,
            file,
            indent=4
        )

    print("\n====================================")
    print("ALL THREE INDEXES CREATED")
    print("====================================")

    for result in all_results:
        print(
            result["variant_id"],
            "| Chunks:", result["total_chunks"],
            "| Time:", result["indexing_time_seconds"], "seconds"
        )

    print("\nResults saved to:")
    print(INDEX_RESULTS_FILE)


if __name__ == "__main__":
    main()
