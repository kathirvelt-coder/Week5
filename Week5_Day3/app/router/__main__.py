from app.router import route_question


test_questions = [
    # Policy questions
    "What is the employee policy handbook about?",
    "What is the employee leave policy?",
    "What are the workplace standards and guidelines?",

    # Database questions
    "How many employees work in the IT department?",
    "What is the leave balance for employee 101?",
    "Show the November 2026 payslip for employee 104.",

    # Mixed questions
    "According to the leave policy, what is employee 101's leave balance?",
    "What does the employee handbook say about workplace rules, and show employee 104's November 2026 payslip."
]


print("\n========== ENTERPRISE QUESTION ROUTER ==========")

for index, question in enumerate(test_questions, start=1):

    print("\n" + "=" * 60)
    print(f"TEST {index}")
    print("Question:", question)

    result = route_question(question)

    print("Route chosen:", result["route"])
    print("\nAnswer:")
    print(result["answer"])

    print("\nSources:")
    for source in result["sources"]:
        print(source)