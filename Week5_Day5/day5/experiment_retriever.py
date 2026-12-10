
import os
import re
import chromadb

from rank_bm25 import BM25Okapi

from app.ingestion.pipeline import (
    POLICY_DIR,
    EXPORT_DIR,
    chunk_documents
)
from app.ingestion.unified_loader import load_document
from app.ingestion.csv_loader import load_csv


def tokenize(text):
    """Tokenize text while preserving codes such as HR-204."""
    return re.findall(
        r"[a-zA-Z0-9]+(?:-[a-zA-Z0-9]+)*",
        text.lower()
    )


def load_all_documents():
    """Load the same PDF and CSV sources used by Day4."""
    documents = []

    for folder in [POLICY_DIR, EXPORT_DIR]:
        if not os.path.isdir(folder):
            continue

        for filename in sorted(os.listdir(folder)):
            path = os.path.join(folder, filename)

            if not os.path.isfile(path):
                continue

            extension = os.path.splitext(path)[1].lower()

            if extension == ".csv":
                documents.extend(load_csv(path))

            elif extension == ".pdf":
                documents.extend(load_document(path))

    return documents


class ExperimentRetriever:

    def __init__(
        self,
        variant_name,
        chunk_size,
        overlap,
        use_bm25,
        use_reranker,
        embedding_model,
        reset_index=True
    ):
        self.variant_name = variant_name
        self.chunk_size = chunk_size
        self.overlap = overlap
        self.use_bm25 = use_bm25
        self.use_reranker = use_reranker
        self.embedding_model = embedding_model

        self.db_path = os.path.join(
            "day5",
            "indexes",
            variant_name
        )

        os.makedirs(self.db_path, exist_ok=True)

        self.client = chromadb.PersistentClient(
            path=self.db_path
        )

        # Building an index resets only this experiment's collection.
        # Evaluation opens the existing collection without deleting it.
        if reset_index:
            try:
                self.client.delete_collection(
                    "experiment_documents"
                )
            except Exception:
                pass

            self.collection = self.client.create_collection(
                name="experiment_documents",
                metadata={"hnsw:space": "cosine"}
            )

        else:
            self.collection = self.client.get_collection(
                "experiment_documents"
            )

        self.bm25_index = None
        self.bm25_documents = []
        self.bm25_ids = []
        self.bm25_metadatas = []

    def build_index(self):
        """Build an independent ChromaDB index."""

        documents = load_all_documents()

        chunks = chunk_documents(
            documents,
            chunk_size=self.chunk_size,
            overlap=self.overlap
        )

        if not chunks:
            raise ValueError("No document chunks found.")

        ids = []
        texts = []
        metadatas = []

        for index, chunk in enumerate(chunks):
            metadata = chunk.get("metadata", {})

            ids.append(f"{self.variant_name}_{index}")
            texts.append(chunk["text"])

            metadatas.append({
                "source": str(
                    chunk.get("source", "unknown")
                ),
                "source_type": str(
                    metadata.get("source_type", "unknown")
                ),
                "file_name": str(
                    metadata.get("file_name", "unknown")
                ),
                "page_or_section": str(
                    chunk.get("page_or_section", "unknown")
                ),
                "emp_id": str(
                    metadata.get("emp_id", "")
                ),
                "record_type": str(
                    metadata.get("record_type", "")
                )
            })

        embeddings = self.embedding_model.encode(
            texts,
            show_progress_bar=True
        ).tolist()

        self.collection.add(
            ids=ids,
            documents=texts,
            embeddings=embeddings,
            metadatas=metadatas
        )

        print(f"\n{self.variant_name} index created.")
        print("Documents:", len(documents))
        print("Chunks:", len(chunks))
        print("Chunk size:", self.chunk_size)
        print("Overlap:", self.overlap)
        print("ChromaDB path:", self.db_path)

    def build_bm25(self):
        """Build a separate BM25 index for PDF chunks."""

        if self.bm25_index is not None:
            return

        data = self.collection.get(
            where={"source_type": "pdf"},
            include=["documents", "metadatas"]
        )

        self.bm25_documents = data["documents"]
        self.bm25_ids = data["ids"]
        self.bm25_metadatas = data["metadatas"]

        if not self.bm25_documents:
            return

        tokenized = [
            tokenize(document)
            for document in self.bm25_documents
        ]

        self.bm25_index = BM25Okapi(tokenized)

    def vector_search(self, query, k=20):
        """Search PDF chunks using vector similarity."""

        pdf_data = self.collection.get(
            where={"source_type": "pdf"},
            include=["metadatas"]
        )

        pdf_count = len(pdf_data["ids"])

        if pdf_count == 0:
            return []

        query_embedding = self.embedding_model.encode(
            [query]
        ).tolist()

        results = self.collection.query(
            query_embeddings=query_embedding,
            n_results=min(k, pdf_count),
            where={"source_type": "pdf"},
            include=[
                "documents",
                "metadatas",
                "distances"
            ]
        )

        output = []

        for index, document in enumerate(
            results["documents"][0]
        ):
            distance = results["distances"][0][index]

            output.append({
                "id": results["ids"][0][index],
                "text": document,
                "metadata": results["metadatas"][0][index],
                "distance": float(distance),
                "score": float(1 - distance)
            })

        return output

    def bm25_search(self, query, k=20):
        """Search this variant's BM25 index."""

        self.build_bm25()

        if self.bm25_index is None:
            return []

        scores = self.bm25_index.get_scores(
            tokenize(query)
        )

        ranked = sorted(
            range(len(scores)),
            key=lambda index: scores[index],
            reverse=True
        )

        output = []

        for index in ranked[:k]:
            output.append({
                "id": self.bm25_ids[index],
                "text": self.bm25_documents[index],
                "metadata": self.bm25_metadatas[index],
                "score": float(scores[index])
            })

        return output

    def retrieve(
        self,
        query,
        top_k=5,
        candidate_k=20
    ):
        """Perform vector, BM25, or hybrid retrieval."""

        vector_results = self.vector_search(
            query,
            k=candidate_k
        )

        if not self.use_bm25:
            results = vector_results

        else:
            bm25_results = self.bm25_search(
                query,
                k=candidate_k
            )

            scores = {}
            documents = {}

            # Reciprocal Rank Fusion
            for rank, item in enumerate(
                bm25_results,
                start=1
            ):
                doc_id = item["id"]

                scores[doc_id] = scores.get(
                    doc_id, 0
                ) + (0.5 / (60 + rank))

                documents[doc_id] = item.copy()

            for rank, item in enumerate(
                vector_results,
                start=1
            ):
                doc_id = item["id"]

                scores[doc_id] = scores.get(
                    doc_id, 0
                ) + (0.5 / (60 + rank))

                documents[doc_id] = item.copy()

            results = sorted(
                documents.values(),
                key=lambda item: scores[item["id"]],
                reverse=True
            )

        results = results[:candidate_k]

        if self.use_reranker:
            from app.rag.reranker import rerank_documents

            results = rerank_documents(
                query,
                results,
                top_k=top_k
            )
        else:
            results = results[:top_k]

        return results
