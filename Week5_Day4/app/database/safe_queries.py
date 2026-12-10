
from app.database.mock_db import employees, leaves, payslips


def get_leave_balance(emp_id):
    """Get leave balance for one employee."""

    records = [
        leave for leave in leaves
        if leave["emp_id"] == emp_id
    ]

    if not records:
        return {
            "success": False,
            "message": f"No leave records found for employee {emp_id}"
        }

    employee = next(
        (emp for emp in employees if emp["emp_id"] == emp_id),
        None
    )

    return {
        "success": True,
        "employee_name": employee["name"] if employee else "Unknown",
        "emp_id": emp_id,
        "leave_details": records
    }


def get_payslip(emp_id, month):
    """Get payslip for an employee and month."""

    record = next(
        (
            slip for slip in payslips
            if slip["emp_id"] == emp_id
            and slip["month"].lower() == month.lower()
        ),
        None
    )

    if not record:
        return {
            "success": False,
            "message": f"No payslip found for employee {emp_id} in {month}"
        }

    return {
        "success": True,
        "payslip": record
    }


def count_employees(department):
    """Count employees in a department."""

    matching = [
        emp for emp in employees
        if emp["department"].lower() == department.lower()
    ]

    return {
        "success": True,
        "department": department,
        "employee_count": len(matching)
    }


if __name__ == "__main__":
    print("========== SAFE QUERY TESTS ==========")

    print("\n1. Leave balance:")
    print(get_leave_balance(101))

    print("\n2. Payslip:")
    print(get_payslip(101, "November 2026"))

    print("\n3. Employee count:")
    print(count_employees("IT"))
