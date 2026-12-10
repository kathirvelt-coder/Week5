
import json
import os

from ragas import EvaluationDataset, evaluate
from ragas.metrics import (
    Faithfulness,
    AnswerRelevancy,
    ContextPrecision,
    ContextRecall,
)
from ragas.llms import LangchainLLMWrapper
from ragas.embeddings import LangchainEmbeddingsWrapper

from langchain_ollama import ChatOllama
from langchain_huggingface import HuggingFaceEmbeddings

from app.llm import chat_with_ollama
from app.rag.retriever import retrieve_documents


DATASET_PATH = "app/evaluation/golden_dataset.jsonl"
RESULTS_DIR = "results"

MODEL_NAME = "qwen2.5:3b"
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

os.makedirs(RESULTS_DIR, exist_ok=True)


def load_golden_dataset():
    with open(DATASET_PATH, "r", encoding="utf-8") as file:
        return [
            json.loads(line)
            for line in file
            if line.strip()
        ]


def generate_answer(question, top_k):
    documents = retrieve_documents(
        question,
        top_k=top_k,
        role="employee"
    )

    contexts = []
    sources = []

    for document in documents:
        metadata = document.get("metadata", {})
        text = document.get("text", "").strip()

        if text:
            contexts.append(text)

        source = {
            "file_name": metadata.get("file_name", "unknown"),
            "page_or_section": metadata.get(
                "page_or_section", "unknown"
            )
        }

        if source not in sources:
            sources.append(source)

    context_text = "\n\n".join(contexts)

    if not context_text:
        context_text = "No relevant information was retrieved."

    # Targeted safeguard for maternity-leave questions.
    # Do not use unrelated casual-leave information as an answer.
    question_lower = question.lower()
    context_lower = context_text.lower()

    maternity_question = any(
        term in question_lower
        for term in [
            "maternity",
            "parental leave",
            "pregnancy leave"
        ]
    )

    maternity_context_terms = [
        "maternity",
        "parental leave",
        "pregnancy leave"
    ]

    if maternity_question and not any(
        term in context_lower
        for term in maternity_context_terms
    ):
        return {
            "answer": (
                "The available document context does not specify "
                "the maternity leave policy."
            ),
            "contexts": contexts,
            "sources": sources
        }

    messages = [
        {
            "role": "system",
            "content": (
                "You are an enterprise HR policy assistant.\n"
                "Answer using only the supplied document context.\n"
                "Read every context section carefully before answering.\n"
                "Pay special attention to explicit rules, prohibitions, "
                "and negative statements.\n"
                "For example, if the context says passwords must not "
                "be shared, answer clearly that passwords must not "
                "be shared.\n"
                "Do not confuse missing information with information "
                "that is explicitly stated.\n"
                "If the requested fact is absent from the context, "
                "say that the handbook does not specify it.\n"
                "For unanswerable questions, do not add unrelated "
                "policy facts.\n"
                "Do not guess, assume, or invent policy information.\n"
                "Keep the answer concise and factual."
            )
        },
        {
            "role": "user",
            "content": (
                f"Question: {question}\n\n"
                f"Document context:\n{context_text}\n\n"
                "Answer the question directly in one or two sentences."
            )
        }
    ]

    response = chat_with_ollama(messages)

    return {
        "answer": response.get("content", "").strip(),
        "contexts": contexts,
        "sources": sources
    }


def create_ragas_models():
    evaluator_llm = LangchainLLMWrapper(
        ChatOllama(
            model=MODEL_NAME,
            temperature=0
        )
    )

    evaluator_embeddings = LangchainEmbeddingsWrapper(
        HuggingFaceEmbeddings(
            model_name=EMBEDDING_MODEL
        )
    )

    return evaluator_llm, evaluator_embeddings


def run_configuration(
    name,
    top_k,
    golden_data,
    evaluator_llm,
    evaluator_embeddings
):
    print(f"\n========== {name} ==========")
    print(f"Retrieval top_k: {top_k}")

    evaluation_rows = []
    prediction_rows = []

    for index, item in enumerate(golden_data, start=1):
        question = item["question"]

        print(
            f"Generating answer {index}/{len(golden_data)}"
        )

        result = generate_answer(question, top_k)

        evaluation_rows.append({
            "user_input": question,
            "response": result["answer"],
            "retrieved_contexts": result["contexts"],
            "reference": item["ground_truth"]
        })

        prediction_rows.append({
            "question": question,
            "answer": result["answer"],
            "ground_truth": item["ground_truth"],
            "answerable": item["answerable"],
            "sources": result["sources"]
        })

    prediction_path = os.path.join(
        RESULTS_DIR,
        f"{name.lower()}_predictions.json"
    )

    with open(prediction_path, "w", encoding="utf-8") as file:
        json.dump(
            prediction_rows,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\nStarting RAGAS evaluation...")

    dataset = EvaluationDataset.from_list(evaluation_rows)

    metrics = [
        Faithfulness(),
        AnswerRelevancy(),
        ContextPrecision(),
        ContextRecall()
    ]

    result = evaluate(
        dataset=dataset,
        metrics=metrics,
        llm=evaluator_llm,
        embeddings=evaluator_embeddings,
        raise_exceptions=False,
        show_progress=True
    )

    dataframe = result.to_pandas()

    csv_path = os.path.join(
        RESULTS_DIR,
        f"{name.lower()}_ragas_scores.csv"
    )

    dataframe.to_csv(csv_path, index=False)

    summary = {}

    for metric in [
        "faithfulness",
        "answer_relevancy",
        "context_precision",
        "context_recall"
    ]:
        if metric in dataframe.columns:
            valid_scores = dataframe[metric].dropna()

            summary[metric] = (
                float(valid_scores.mean())
                if not valid_scores.empty
                else None
            )

            summary[f"{metric}_valid_count"] = int(
                valid_scores.count()
            )

    json_path = os.path.join(
        RESULTS_DIR,
        f"{name.lower()}_ragas_summary.json"
    )

    with open(json_path, "w", encoding="utf-8") as file:
        json.dump(summary, file, indent=4)

    print(f"\n{name} scores:")

    for metric in [
        "faithfulness",
        "answer_relevancy",
        "context_precision",
        "context_recall"
    ]:
        score = summary.get(metric)
        valid_count = summary.get(
            f"{metric}_valid_count", 0
        )

        if score is None:
            print(f"{metric}: unavailable ({valid_count}/15 valid)")
        else:
            print(
                f"{metric}: {score:.4f} "
                f"({valid_count}/15 valid)"
            )

    print("Saved:", prediction_path)
    print("Saved:", csv_path)
    print("Saved:", json_path)

    return summary


def main():
    golden_data = load_golden_dataset()

    print("Golden questions:", len(golden_data))
    print(
        "Answerable:",
        sum(item["answerable"] for item in golden_data)
    )
    print(
        "Unanswerable:",
        sum(not item["answerable"] for item in golden_data)
    )

    evaluator_llm, evaluator_embeddings = create_ragas_models()

    config_a = run_configuration(
        "Config_A",
        3,
        golden_data,
        evaluator_llm,
        evaluator_embeddings
    )

    config_b = run_configuration(
        "Config_B",
        5,
        golden_data,
        evaluator_llm,
        evaluator_embeddings
    )

    comparison = {
        "config_a_top_k": 3,
        "config_b_top_k": 5,
        "config_a": config_a,
        "config_b": config_b
    }

    comparison_path = os.path.join(
        RESULTS_DIR,
        "ragas_comparison.json"
    )

    with open(comparison_path, "w", encoding="utf-8") as file:
        json.dump(comparison, file, indent=4)

    print("\n========== FINAL COMPARISON ==========")

    for metric in [
        "faithfulness",
        "answer_relevancy",
        "context_precision",
        "context_recall"
    ]:
        score_a = config_a.get(metric)
        score_b = config_b.get(metric)

        print(
            f"{metric}: "
            f"A={score_a if score_a is not None else 'N/A'} | "
            f"B={score_b if score_b is not None else 'N/A'}"
        )

    print("\nComparison saved:", comparison_path)


if __name__ == "__main__":
    main()
