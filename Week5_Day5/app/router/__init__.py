
from app.rag.answer import answer_policy_question
from app.tools.tool_agent import ask_database_assistant


def classify_question(question):
    """Decide whether a question needs RAG, database tools, or both."""

    text = question.lower()

    database_keywords = [
        "leave balance",
        "remaining leave",
        "used leave",
        "payslip",
        "salary",
        "net pay",
        "deduction",
        "how many employees",
        "employee count",
        "count employees",
        "department count",
        "emp_id",
        "employee id",
        "employee 101",
        "employee 104",
        "employee 102",
        "employee 103",
        "employee 105",
        "employee 106",
        "employee 107",
        "employee 108",
        "employee 109",
        "employee 110"
    ]

    policy_keywords = [
        "policy",
        "handbook",
        "rules",
        "guidelines",
        "eligibility",
        "working hours",
        "office hours",
        "leave entitlement",
        "leave application",
        "leave procedure",
        "casual leave",
        "maternity leave",
        "annual leave",
        "notice period",
        "workplace standards"
    ]

    needs_database = any(
        keyword in text for keyword in database_keywords
    )

    needs_rag = any(
        keyword in text for keyword in policy_keywords
    )

    if needs_database and needs_rag:
        return "both"

    if needs_database:
        return "database"

    if needs_rag:
        return "rag"

    return "unknown"


def route_question(question):
    """Route a question and return its answer and sources."""

    route = classify_question(question)

    result = {
        "question": question,
        "route": route,
        "answer": "",
        "sources": []
    }

    if route == "rag":

        rag_result = answer_policy_question(question)

        result["answer"] = rag_result["answer"]
        result["sources"] = rag_result["sources"]

    elif route == "database":

        database_answer = ask_database_assistant(question)

        result["answer"] = database_answer
        result["sources"] = [
            "Mock database via database tools"
        ]

    elif route == "both":

        text = question.lower()

        # Separate the policy question from employee data.
        if "leave" in text and "balance" in text:

            policy_question = (
                "What is the employee leave policy?"
            )

        elif "workplace rules" in text:

            policy_question = (
                "What are the workplace standards and guidelines?"
            )

        else:

            policy_question = question

        # Get policy information from RAG.
        rag_result = answer_policy_question(policy_question)

        # Get employee-specific information from database tools.
        database_answer = ask_database_assistant(question)

        result["answer"] = (
            "POLICY INFORMATION:\n"
            + rag_result["answer"]
            + "\n\nDATABASE INFORMATION:\n"
            + database_answer
        )

        result["sources"] = (
            rag_result["sources"]
            + ["Mock database via database tools"]
        )

    else:

        result["answer"] = (
            "Please clarify whether you are asking about "
            "an employee record or an organization policy."
        )

    return result


if __name__ == "__main__":

    test_questions = [

        # 3 policy questions
        "What is the employee policy handbook about?",
        "What is the employee leave policy?",
        "What are the workplace standards and guidelines?",

        # 3 database questions
        "How many employees work in the IT department?",
        "What is the leave balance for employee 101?",
        "Show the November 2026 payslip for employee 104.",

        # 2 mixed questions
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
