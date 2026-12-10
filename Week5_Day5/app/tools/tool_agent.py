
import json

from app.llm import chat_with_ollama
from app.tools.database_tools import (
    DATABASE_TOOL_SCHEMAS,
    run_database_tool
)


def format_database_result(result):

    if not result.get("success"):
        return "Database lookup failed: " + str(result)

    # Employee count
    if "employee_count" in result:
        return (
            f"There are {result['employee_count']} employees "
            f"working in the {result['department']} department."
        )

    # Leave balance
    if "leave_details" in result:

        employee = result["employee_name"]
        emp_id = result["emp_id"]

        details = result["leave_details"]

        if not details:
            return f"No leave records found for employee {emp_id}."

        lines = [
            f"Leave balance for {employee} (Employee ID: {emp_id}):"
        ]

        for leave in details:
            lines.append(
                f"- {leave['leave_type']}: "
                f"{leave['remaining_days']} days remaining "
                f"(Total: {leave['total_days']}, "
                f"Used: {leave['used_days']})"
            )

        return "\n".join(lines)

    # Payslip
    if "payslip" in result:

        payslip = result["payslip"]

        if not payslip:
            return "No payslip found for the requested employee and month."

        return (
            f"Payslip for employee {payslip['emp_id']} "
            f"for {payslip['month']}:\n"
            f"- Basic Salary: {payslip['basic_salary']:,}\n"
            f"- Deductions: {payslip['deductions']:,}\n"
            f"- Net Salary: {payslip['net_salary']:,}"
        )

    return str(result)


def ask_database_assistant(question):

    messages = [
        {
            "role": "system",
            "content": (
                "You are an enterprise database assistant. "
                "Use the available tools to answer questions about "
                "employee leave balances, payslips and department counts. "
                "Never invent database information."
            )
        },
        {
            "role": "user",
            "content": question
        }
    ]

    response = chat_with_ollama(
        messages,
        tools=DATABASE_TOOL_SCHEMAS
    )

    tool_calls = response.get("tool_calls", [])

    if not tool_calls:
        return response.get("content", "")

    tool_results = []

    for tool_call in tool_calls:

        function = tool_call["function"]

        tool_name = function["name"]
        arguments = function["arguments"]

        result = run_database_tool(
            tool_name,
            arguments
        )

        print(f"\nTool called: {tool_name}")
        print("Tool result:", result)

        tool_results.append(result)

    # Format verified database results directly.
    if len(tool_results) == 1:
        return format_database_result(tool_results[0])

    return "\n\n".join(
        format_database_result(result)
        for result in tool_results
    )


if __name__ == "__main__":

    questions = [
        "How many employees are working in the IT department?",
        "What is the leave balance for employee 101?",
        "Show me the November 2026 payslip for employee 104."
    ]

    for question in questions:

        print("\n" + "=" * 50)
        print("User:", question)

        answer = ask_database_assistant(question)

        print("\nAssistant:", answer)
