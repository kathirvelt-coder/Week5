
# Mock PostgreSQL database
# Three tables: employees, leaves, payslips


employees = [
    {
        "emp_id": 101,
        "name": "Arun Kumar",
        "department": "IT",
        "designation": "Software Engineer",
        "salary": 45000
    },
    {
        "emp_id": 102,
        "name": "Priya Sharma",
        "department": "HR",
        "designation": "HR Executive",
        "salary": 38000
    },
    {
        "emp_id": 103,
        "name": "Rahul Verma",
        "department": "Finance",
        "designation": "Accountant",
        "salary": 42000
    },
    {
        "emp_id": 104,
        "name": "Divya Nair",
        "department": "IT",
        "designation": "Senior Developer",
        "salary": 65000
    },
    {
        "emp_id": 105,
        "name": "Karthik Raj",
        "department": "Sales",
        "designation": "Sales Executive",
        "salary": 35000
    },
    {
        "emp_id": 106,
        "name": "Meena Devi",
        "department": "HR",
        "designation": "HR Manager",
        "salary": 58000
    },
    {
        "emp_id": 107,
        "name": "Suresh Babu",
        "department": "Finance",
        "designation": "Financial Analyst",
        "salary": 50000
    },
    {
        "emp_id": 108,
        "name": "Nisha Patel",
        "department": "IT",
        "designation": "Data Analyst",
        "salary": 48000
    },
    {
        "emp_id": 109,
        "name": "Vijay Kumar",
        "department": "Sales",
        "designation": "Sales Manager",
        "salary": 62000
    },
    {
        "emp_id": 110,
        "name": "Anitha Rao",
        "department": "IT",
        "designation": "QA Engineer",
        "salary": 44000
    }
]


leaves = [
    {"leave_id": 1, "emp_id": 101, "leave_type": "Casual Leave",
     "total_days": 12, "used_days": 4, "remaining_days": 8},
    {"leave_id": 2, "emp_id": 102, "leave_type": "Sick Leave",
     "total_days": 10, "used_days": 3, "remaining_days": 7},
    {"leave_id": 3, "emp_id": 103, "leave_type": "Casual Leave",
     "total_days": 12, "used_days": 6, "remaining_days": 6},
    {"leave_id": 4, "emp_id": 104, "leave_type": "Annual Leave",
     "total_days": 15, "used_days": 5, "remaining_days": 10},
    {"leave_id": 5, "emp_id": 105, "leave_type": "Casual Leave",
     "total_days": 12, "used_days": 2, "remaining_days": 10},
    {"leave_id": 6, "emp_id": 106, "leave_type": "Sick Leave",
     "total_days": 10, "used_days": 4, "remaining_days": 6},
    {"leave_id": 7, "emp_id": 107, "leave_type": "Casual Leave",
     "total_days": 12, "used_days": 8, "remaining_days": 4},
    {"leave_id": 8, "emp_id": 108, "leave_type": "Annual Leave",
     "total_days": 15, "used_days": 7, "remaining_days": 8},
    {"leave_id": 9, "emp_id": 109, "leave_type": "Casual Leave",
     "total_days": 12, "used_days": 3, "remaining_days": 9},
    {"leave_id": 10, "emp_id": 110, "leave_type": "Sick Leave",
     "total_days": 10, "used_days": 2, "remaining_days": 8}
]


payslips = [
    {"emp_id": 101, "month": "November 2026",
     "basic_salary": 45000, "deductions": 3000, "net_salary": 42000},
    {"emp_id": 102, "month": "November 2026",
     "basic_salary": 38000, "deductions": 2000, "net_salary": 36000},
    {"emp_id": 103, "month": "November 2026",
     "basic_salary": 42000, "deductions": 2500, "net_salary": 39500},
    {"emp_id": 104, "month": "November 2026",
     "basic_salary": 65000, "deductions": 5000, "net_salary": 60000},
    {"emp_id": 105, "month": "November 2026",
     "basic_salary": 35000, "deductions": 1500, "net_salary": 33500},
    {"emp_id": 106, "month": "November 2026",
     "basic_salary": 58000, "deductions": 4000, "net_salary": 54000},
    {"emp_id": 107, "month": "November 2026",
     "basic_salary": 50000, "deductions": 3500, "net_salary": 46500},
    {"emp_id": 108, "month": "November 2026",
     "basic_salary": 48000, "deductions": 2500, "net_salary": 45500},
    {"emp_id": 109, "month": "November 2026",
     "basic_salary": 62000, "deductions": 4500, "net_salary": 57500},
    {"emp_id": 110, "month": "November 2026",
     "basic_salary": 44000, "deductions": 2500, "net_salary": 41500}
]


if __name__ == "__main__":
    print("========== MOCK DATABASE ==========")
    print("Employees:", len(employees))
    print("Leaves:", len(leaves))
    print("Payslips:", len(payslips))
