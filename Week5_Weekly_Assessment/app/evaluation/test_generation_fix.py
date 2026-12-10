
from app.evaluation.run_ragas_evaluation import generate_answer

questions = [
    "Are employees allowed to share their passwords with colleagues?",
    "How many days of paid maternity leave does the handbook provide?",
    "On which date is the monthly salary paid?"
]

for question in questions:
    result = generate_answer(question, top_k=5)

    print("\n" + "=" * 60)
    print("QUESTION:", question)
    print("ANSWER:", result["answer"])
    print("SOURCES:", result["sources"])

