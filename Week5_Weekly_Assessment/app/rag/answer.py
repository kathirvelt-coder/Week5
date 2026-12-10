
from app.llm import chat_with_ollama
from app.rag.retriever import retrieve_documents


def answer_policy_question(question):
    """Answer a policy question using retrieved document context."""

    results = retrieve_documents(question)

    if not results:
        return {
            "answer": "I couldn't find relevant information in the documents.",
            "sources": []
        }

    context_parts = []
    sources = []

    for result in results:
        metadata = result["metadata"]

        source_name = metadata.get("file_name", "unknown")
        page = metadata.get("page_or_section", "unknown")

        context_parts.append(
            f"Source: {source_name}, Section: {page}\n"
            f"{result['text']}"
        )

        source = {
            "file_name": source_name,
            "page_or_section": page
        }

        if source not in sources:
            sources.append(source)

    context = "\n\n".join(context_parts)

    messages = [
        {
            "role": "system",
            "content": (
                "You are an enterprise policy assistant. "
                "Answer questions using only the supplied document context. "
                "Do not invent facts. "
                "If the answer is not present in the context, "
                "say that the information is not available in the documents."
            )
        },
        {
            "role": "user",
            "content": (
                f"Question: {question}\n\n"
                f"Document context:\n{context}\n\n"
                "Give a clear and concise answer."
            )
        }
    ]

    response = chat_with_ollama(messages)

    return {
        "answer": response.get("content", ""),
        "sources": sources
    }


if __name__ == "__main__":
    question = "What is the employee policy handbook about?"

    result = answer_policy_question(question)

    print("\n========== RAG ANSWER ==========")
    print("Question:", question)
    print("\nAnswer:", result["answer"])
    print("\nSources:")

    for source in result["sources"]:
        print(source)
