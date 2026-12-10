
EMBEDDING_MODEL = "all-MiniLM-L6-v2"

TOP_K = 5
CANDIDATE_K = 20

VARIANTS = {
    "variant_a": {
        "name": "Variant A - Vector Only",
        "chunk_size": 256,
        "overlap": 50,
        "use_bm25": False,
        "use_reranker": False
    },
    "variant_b": {
        "name": "Variant B - Hybrid Retrieval",
        "chunk_size": 512,
        "overlap": 100,
        "use_bm25": True,
        "use_reranker": False
    },
    "variant_c": {
        "name": "Variant C - Hybrid + Reranker",
        "chunk_size": 512,
        "overlap": 100,
        "use_bm25": True,
        "use_reranker": True
    }
}
