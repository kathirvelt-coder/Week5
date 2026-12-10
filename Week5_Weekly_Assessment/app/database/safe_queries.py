
import sqlite3
from pathlib import Path

DB_PATH = Path("data/hr_enterprise.db").resolve()


def get_connection():
    """Open SQLite database in read-only mode."""
    database_uri = DB_PATH.as_uri() + "?mode=ro"
    return sqlite3.connect(database_uri, uri=True)


def get_leave_balance(emp_id):
    try:
        with get_connection() as conn:
            conn.row_factory = sqlite3.Row

            rows = conn.execute("""
                SELECT e.name, l.emp_id, l.leave_id,
                       l.leave_type, l.total_days,
                       l.used_days, l.remaining_days
                FROM leaves l
                JOIN employees e ON e.emp_id = l.emp_id
                WHERE l.emp_id = ?
            """, (emp_id,)).fetchall()

        if not rows:
            return {
                "success": False,
                "message": f"No leave records found for employee {emp_id}"
            }

        return {
            "success": True,
            "employee_name": rows[0]["name"],
            "emp_id": emp_id,
            "leave_details": [dict(row) for row in rows]
        }

    except sqlite3.Error as error:
        return {"success": False, "message": str(error)}


def get_payslip(emp_id, month):
    try:
        with get_connection() as conn:
            conn.row_factory = sqlite3.Row

            row = conn.execute("""
                SELECT *
                FROM payslips
                WHERE emp_id = ? AND LOWER(month) = LOWER(?)
            """, (emp_id, month)).fetchone()

        if not row:
            return {
                "success": False,
                "message": f"No payslip found for employee {emp_id} in {month}"
            }

        return {"success": True, "payslip": dict(row)}

    except sqlite3.Error as error:
        return {"success": False, "message": str(error)}


def count_employees(department):
    try:
        with get_connection() as conn:
            row = conn.execute("""
                SELECT COUNT(*)
                FROM employees
                WHERE LOWER(department) = LOWER(?)
            """, (department,)).fetchone()

        return {
            "success": True,
            "department": department,
            "employee_count": row[0]
        }

    except sqlite3.Error as error:
        return {"success": False, "message": str(error)}


if __name__ == "__main__":
    print("========== READ-ONLY SQL QUERY TESTS ==========")

    print("\n1. Leave balance:")
    print(get_leave_balance(101))

    print("\n2. Payslip:")
    print(get_payslip(104, "November 2026"))

    print("\n3. IT employee count:")
    print(count_employees("IT"))

    print("\n4. SQL injection attempt:")
    print(get_leave_balance("101 OR 1=1"))

    print("\n5. Destructive SQL attempt:")
    try:
        with get_connection() as conn:
            conn.execute("DROP TABLE leaves")
    except sqlite3.Error as error:
        print("BLOCKED:", error)
