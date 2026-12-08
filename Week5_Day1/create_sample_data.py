
from docx import Document
import pandas as pd
import os

# Create data folder if it does not exist
os.makedirs("data", exist_ok=True)

# ---------------------------------
# 1. CREATE WORD DOCUMENT
# ---------------------------------

doc = Document()

doc.add_paragraph("Enterprise Employee Handbook", style="Title")
sections = [
    ("Employee Information", "This section contains employee details and department information."),
    ("Department Overview", "Employees work across different departments."),
    ("Salary Details", "Employee salaries are maintained by the HR department."),
    ("Leave Policy", "Employees can apply for leave through the HR system."),
    ("Attendance Policy", "Employees should maintain regular attendance."),
    ("Performance Review", "Employee performance is reviewed periodically."),
    ("Training and Development", "Employees can participate in training programs."),
    ("Company Guidelines", "All employees must follow company policies.")
]

for heading, paragraph in sections:
    doc.add_heading(heading, level=1)
    doc.add_paragraph(paragraph)

# First table: Employee information
employee_table = doc.add_table(rows=1, cols=5)
employee_table.style = "Table Grid"

headers = ["Employee ID", "Name", "Department", "Salary", "Location"]

for i, header in enumerate(headers):
    employee_table.rows[0].cells[i].text = header

employees = [
    [101, "Arun", "Sales", 30000, "Chennai"],
    [102, "Priya", "HR", 35000, "Bangalore"],
    [103, "Rahul", "IT", 45000, "Hyderabad"],
    [104, "Divya", "Finance", 40000, "Mumbai"]
]

for employee in employees:
    cells = employee_table.add_row().cells
    for i, value in enumerate(employee):
        cells[i].text = str(value)

# Second table: Leave information
leave_table = doc.add_table(rows=1, cols=4)
leave_table.style = "Table Grid"

leave_headers = ["Leave ID", "Employee", "Leave Type", "Days"]

for i, header in enumerate(leave_headers):
    leave_table.rows[0].cells[i].text = header

leaves = [
    [1, "Arun", "Casual Leave", 2],
    [2, "Priya", "Sick Leave", 1],
    [3, "Rahul", "Annual Leave", 3]
]

for leave in leaves:
    cells = leave_table.add_row().cells
    for i, value in enumerate(leave):
        cells[i].text = str(value)

doc.save("data/employees.docx")

# ---------------------------------
# 2. CREATE EXCEL WORKBOOK
# ---------------------------------

employee_data = []

names = ["Arun", "Priya", "Rahul", "Divya", "Kumar",
         "Anitha", "Vijay", "Meena", "Suresh", "Kavya"]

departments = ["Sales", "HR", "IT", "Finance", "Marketing"]
locations = ["Chennai", "Bangalore", "Hyderabad", "Mumbai"]

for i in range(120):
    employee_data.append({
        "EmployeeID": 1001 + i,
        "Name": names[i % len(names)],
        "Department": departments[i % len(departments)],
        "Salary": 30000 + (i % 10) * 2000,
        "Location": locations[i % len(locations)]
    })

employees_df = pd.DataFrame(employee_data)

leave_data = []

leave_types = ["Casual Leave", "Sick Leave", "Annual Leave"]

for i in range(350):
    leave_data.append({
        "LeaveID": 5001 + i,
        "Employee": names[i % len(names)],
        "LeaveType": leave_types[i % len(leave_types)],
        "Days": (i % 5) + 1
    })

leaves_df = pd.DataFrame(leave_data)

with pd.ExcelWriter("data/enterprise_data.xlsx", engine="openpyxl") as writer:
    employees_df.to_excel(writer, sheet_name="Employees", index=False)
    leaves_df.to_excel(writer, sheet_name="Leaves", index=False)

print("Sample files created successfully!")
print("Word file: data/employees.docx")
print("Excel file: data/enterprise_data.xlsx")
print("\nExcel sheet shapes:")
print("Employees:", employees_df.shape)
print("Leaves:", leaves_df.shape)
