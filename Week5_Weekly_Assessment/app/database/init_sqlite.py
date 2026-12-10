
import os
import sqlite3

from app.database.mock_db import employees, leaves, payslips

DB_PATH = "data/hr_enterprise.db"


def initialize_database():
    os.makedirs("data", exist_ok=True)

    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS employees (
                emp_id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                department TEXT NOT NULL,
                designation TEXT NOT NULL,
                salary REAL NOT NULL
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS leaves (
                leave_id INTEGER PRIMARY KEY,
                emp_id INTEGER NOT NULL,
                leave_type TEXT NOT NULL,
                total_days INTEGER,
                used_days INTEGER,
                remaining_days INTEGER,
                FOREIGN KEY (emp_id) REFERENCES employees(emp_id)
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS payslips (
                emp_id INTEGER NOT NULL,
                month TEXT NOT NULL,
                basic_salary REAL,
                deductions REAL,
                net_salary REAL,
                PRIMARY KEY (emp_id, month),
                FOREIGN KEY (emp_id) REFERENCES employees(emp_id)
            )
        """)

        cursor.executemany("""
            INSERT OR REPLACE INTO employees
            VALUES (?, ?, ?, ?, ?)
        """, [
            (
                e["emp_id"], e["name"], e["department"],
                e["designation"], e["salary"]
            )
            for e in employees
        ])

        cursor.executemany("""
            INSERT OR REPLACE INTO leaves
            VALUES (?, ?, ?, ?, ?, ?)
        """, [
            (
                l["leave_id"], l["emp_id"], l["leave_type"],
                l["total_days"], l["used_days"], l["remaining_days"]
            )
            for l in leaves
        ])

        cursor.executemany("""
            INSERT OR REPLACE INTO payslips
            VALUES (?, ?, ?, ?, ?)
        """, [
            (
                p["emp_id"], p["month"], p["basic_salary"],
                p["deductions"], p["net_salary"]
            )
            for p in payslips
        ])

        conn.commit()

    print("SQLite database initialized successfully.")
    print("Employees:", len(employees))
    print("Leave records:", len(leaves))
    print("Payslips:", len(payslips))
    print("Database:", DB_PATH)


if __name__ == "__main__":
    initialize_database()
