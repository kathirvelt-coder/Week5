
from app.llm import chat_with_ollama
from app.rag.retriever import configured_search


def answer_policy_question(question, use_reranker=None):
    results = configured_search(
        question,
        use_reranker_override=use_reranker
    )

    if not results:
        return {
            "answer": "I don't know",
            "sources": [],
            "contexts": []
        }

    contexts = []
    sources = []

    for result in results:
        metadata = result.get("metadata", {})
        source_name = metadata.get("file_name", "unknown")
        page = metadata.get("page_or_section", "unknown")

        contexts.append(
            f"Source: {source_name}, Page/Section: {page}\n"
            f"{result['text']}"
        )

        source = {
            "file_name": source_name,
            "page_or_section": page
        }

        if source not in sources:
            sources.append(source)

    context = "\n\n".join(contexts)

    messages = [
        {
            "role": "system",
            "content": (
                "You are a reliable enterprise policy assistant.\n"
                "Follow these rules carefully:\n"
                "1. Read all supplied context before answering.\n"
                "2. Find the exact sentence or information that answers "
                "the user's question.\n"
                "3. If the context directly answers the question, "
                "you MUST provide that answer.\n"
                "4. Do not refuse when the answer is clearly present.\n"
                "5. Use only facts from the supplied context.\n"
                "6. Never invent or assume company policies.\n"
                "7. If the answer is genuinely absent from the context, "
                "respond with exactly: I don't know\n"
                "8. Keep answers short and direct.\n"
                "9. Do not add unrelated information."
            )
        },
        {
            "role": "user",
            "content": (
                f"Question: {question}\n\n"
                f"Document context:\n{context}\n\n"
                "Answer the question using the supplied context."
            )
        }
    ]

    response = chat_with_ollama(messages)
    answer = response.get("content", "").strip()

    return {
        "answer": answer or "I don't know",
        "sources": sources,
        "contexts": contexts
    }


if __name__ == "__main__":
    questions = [
        "Should employees share their passwords with colleagues?",
        "What are the regular office working hours?",
        "What is the company's official annual bonus percentage?"
    ]

    for question in questions:
        result = answer_policy_question(question)

        print("\n========== QUESTION ==========")
        print(question)

        print("\n========== ANSWER ==========")
        print(result["answer"])

        print("\n========== SOURCES ==========")
        for source in result["sources"]:
            print(source)
