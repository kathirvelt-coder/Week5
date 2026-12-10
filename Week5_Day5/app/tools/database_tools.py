
from app.database.safe_queries import (
    get_leave_balance,
    get_payslip,
    count_employees
)


# Tool definitions for Ollama
DATABASE_TOOL_SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": "get_leave_balance",
            "description": "Get leave balance details for an employee using employee ID.",
            "parameters": {
                "type": "object",
                "properties": {
                    "emp_id": {
                        "type": "integer",
                        "description": "Employee ID"
                    }
                },
                "required": ["emp_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_payslip",
            "description": "Get an employee payslip for a particular month.",
            "parameters": {
                "type": "object",
                "properties": {
                    "emp_id": {
                        "type": "integer",
                        "description": "Employee ID"
                    },
                    "month": {
                        "type": "string",
                        "description": "Payslip month, for example November 2026"
                    }
                },
                "required": ["emp_id", "month"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "count_employees",
            "description": "Count employees in a particular department.",
            "parameters": {
                "type": "object",
                "properties": {
                    "department": {
                        "type": "string",
                        "description": "Department name, for example IT"
                    }
                },
                "required": ["department"]
            }
        }
    }
]


def run_database_tool(tool_name, arguments):
    """Execute an approved database tool."""

    if tool_name == "get_leave_balance":
        return get_leave_balance(arguments["emp_id"])

    elif tool_name == "get_payslip":
        return get_payslip(
            arguments["emp_id"],
            arguments["month"]
        )

    elif tool_name == "count_employees":
        return count_employees(arguments["department"])

    return {
        "success": False,
        "message": f"Unknown tool: {tool_name}"
    }


if __name__ == "__main__":
    print("========== DATABASE TOOL SCHEMA TEST ==========")

    for tool in DATABASE_TOOL_SCHEMAS:
        print(tool["function"]["name"])

    print("\nTotal available tools:", len(DATABASE_TOOL_SCHEMAS))
