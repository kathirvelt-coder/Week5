
import json
from pathlib import Path

questions = [
    # 15 PDF questions: 10 answerable + 5 unanswerable
    {
        "question": "How many casual leave days are employees entitled to per year?",
        "ground_truth": "Employees are entitled to 12 casual leave days per year.",
        "source": "large_policy.pdf",
        "page": "3"
    },
    {
        "question": "What is the maximum number of consecutive casual leave days allowed?",
        "ground_truth": "Employees can take a maximum of 5 consecutive casual leave days per application.",
        "source": "large_policy.pdf",
        "page": "3"
    },
    {
        "question": "Whom should employees notify if they are unexpectedly absent?",
        "ground_truth": "Employees should notify their reporting manager as soon as possible.",
        "source": "large_policy.pdf",
        "page": "3"
    },
    {
        "question": "What are the regular office working hours?",
        "ground_truth": "Regular office working hours are 9 AM to 5 PM, Monday through Friday.",
        "source": "large_policy.pdf",
        "page": "4"
    },
    {
        "question": "What should an employee do if they expect to arrive late?",
        "ground_truth": "The employee should notify their manager if they expect to be late.",
        "source": "large_policy.pdf",
        "page": "4"
    },
    {
        "question": "Can an employee record attendance on behalf of another person?",
        "ground_truth": "No. Employees must not record attendance on behalf of another person.",
        "source": "large_policy.pdf",
        "page": "4"
    },
    {
        "question": "What types of workplace behavior are unacceptable?",
        "ground_truth": "Harassment, bullying, discrimination, intimidation, and threatening behavior are unacceptable.",
        "source": "large_policy.pdf",
        "page": "5"
    },
    {
        "question": "Whom can employees contact to report workplace harassment?",
        "ground_truth": "Employees can report workplace harassment to their manager or HR.",
        "source": "large_policy.pdf",
        "page": "5"
    },
    {
        "question": "Should employees share their passwords with colleagues?",
        "ground_truth": "No. Employees must not share their passwords.",
        "source": "large_policy.pdf",
        "page": "6"
    },
    {
        "question": "What should employees do when leaving their devices unattended?",
        "ground_truth": "Employees should lock unattended devices.",
        "source": "large_policy.pdf",
        "page": "6"
    },
    {
        "question": "What is the company's official annual bonus percentage?",
        "ground_truth": "I don't know",
        "source": "not_in_corpus",
        "page": "N/A"
    },
    {
        "question": "What is the exact company office street address?",
        "ground_truth": "I don't know",
        "source": "not_in_corpus",
        "page": "N/A"
    },
    {
        "question": "How many paid festival holidays are provided each year?",
        "ground_truth": "I don't know",
        "source": "not_in_corpus",
        "page": "N/A"
    },
    {
        "question": "What is the company's official employee promotion percentage?",
        "ground_truth": "I don't know",
        "source": "not_in_corpus",
        "page": "N/A"
    },
    {
        "question": "What is the exact retirement age specified by the company?",
        "ground_truth": "I don't know",
        "source": "not_in_corpus",
        "page": "N/A"
    },

    # 8 CSV questions
    {
        "question": "What is the designation of employee Arun Kumar?",
        "ground_truth": "Arun Kumar is a Software Engineer.",
        "source": "employees.csv",
        "page": "N/A"
    },
    {
        "question": "Which department does Priya Sharma work in?",
        "ground_truth": "Priya Sharma works in the HR department.",
        "source": "employees.csv",
        "page": "N/A"
    },
    {
        "question": "What is the salary of Divya Nair?",
        "ground_truth": "Divya Nair's salary is 65000.",
        "source": "employees.csv",
        "page": "N/A"
    },
    {
        "question": "Who is the Finance department's Financial Analyst?",
        "ground_truth": "Suresh Babu is the Financial Analyst in the Finance department.",
        "source": "employees.csv",
        "page": "N/A"
    },
    {
        "question": "How many employees belong to the IT department?",
        "ground_truth": "There are 4 employees in the IT department.",
        "source": "employees.csv",
        "page": "N/A"
    },
    {
        "question": "How many casual leave days does employee 101 have remaining?",
        "ground_truth": "Employee 101 has 8 casual leave days remaining.",
        "source": "leaves.csv",
        "page": "N/A"
    },
    {
        "question": "How many annual leave days does employee 104 have remaining?",
        "ground_truth": "Employee 104 has 10 annual leave days remaining.",
        "source": "leaves.csv",
        "page": "N/A"
    },
    {
        "question": "How many sick leave days does employee 110 have remaining?",
        "ground_truth": "Employee 110 has 8 sick leave days remaining.",
        "source": "leaves.csv",
        "page": "N/A"
    },

    # 7 SQL tool questions
    {
        "question": "How many employees work in the Finance department?",
        "ground_truth": "There are 2 employees in the Finance department.",
        "source": "count_employees",
        "page": "N/A"
    },
    {
        "question": "How many employees work in the HR department?",
        "ground_truth": "There are 2 employees in the HR department.",
        "source": "count_employees",
        "page": "N/A"
    },
    {
        "question": "How many employees work in the Sales department?",
        "ground_truth": "There are 2 employees in the Sales department.",
        "source": "count_employees",
        "page": "N/A"
    },
    {
        "question": "What is employee 101's remaining casual leave balance?",
        "ground_truth": "Employee 101 has 8 casual leave days remaining.",
        "source": "get_leave_balance",
        "page": "N/A"
    },
    {
        "question": "What is employee 104's remaining annual leave balance?",
        "ground_truth": "Employee 104 has 10 annual leave days remaining.",
        "source": "get_leave_balance",
        "page": "N/A"
    },
    {
        "question": "What is Arun Kumar's net salary for November 2026?",
        "ground_truth": "Arun Kumar's net salary for November 2026 is 42000.",
        "source": "get_payslip",
        "page": "N/A"
    },
    {
        "question": "What is Divya Nair's net salary for November 2026?",
        "ground_truth": "Divya Nair's net salary for November 2026 is 60000.",
        "source": "get_payslip",
        "page": "N/A"
    }
]

output_path = Path("data/golden_30.jsonl")
output_path.parent.mkdir(parents=True, exist_ok=True)

with output_path.open("w", encoding="utf-8") as file:
    for item in questions:
        file.write(json.dumps(item, ensure_ascii=False) + "\n")

print("Golden dataset created successfully!")
print("Total questions:", len(questions))
print("PDF questions:", sum(q["source"] in ["large_policy.pdf", "not_in_corpus"] for q in questions))
print("CSV questions:", sum(q["source"] in ["employees.csv", "leaves.csv"] for q in questions))
print("SQL questions:", sum(q["source"] in ["count_employees", "get_leave_balance", "get_payslip"] for q in questions))
print("Unanswerable questions:", sum(q["ground_truth"] == "I don't know" for q in questions))
print("Saved to:", output_path.resolve())

assert len(questions) == 30
assert sum(q["ground_truth"] == "I don't know" for q in questions) == 5
