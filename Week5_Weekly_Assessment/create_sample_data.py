
import os
import io
import pymupdf
import pandas as pd

from PIL import Image
from docx import Document


os.makedirs("data/policies", exist_ok=True)
os.makedirs("data/exports", exist_ok=True)


# ==========================================
# 1. CREATE A GENUINELY SCANNED PDF
# ==========================================

source_pdf = "data/policies/day1_policy.pdf"
scanned_pdf = "data/policies/scanned_policy.pdf"

with pymupdf.open(source_pdf) as original:
    page = original[0]

    pix = page.get_pixmap(
        matrix=pymupdf.Matrix(2, 2),
        alpha=False
    )

    image_bytes = pix.tobytes("png")

    new_pdf = pymupdf.open()
    new_page = new_pdf.new_page(
        width=page.rect.width,
        height=page.rect.height
    )

    new_page.insert_image(
        new_page.rect,
        stream=image_bytes
    )

    new_pdf.save(scanned_pdf)
    new_pdf.close()

print("Scanned PDF created:", scanned_pdf)


# ==========================================
# 2. CREATE DOCX HANDBOOK
# ==========================================

docx_path = "data/exports/hr_handbook.docx"

doc = Document()

doc.add_heading("HR Employee Handbook", 0)

doc.add_heading("Leave Policy", level=1)
doc.add_paragraph(
    "Employees receive 12 casual leave days per calendar year."
)
doc.add_paragraph(
    "A maximum of 5 consecutive casual leave days can be requested."
)
doc.add_paragraph(
    "Employees must inform their reporting manager before taking leave."
)

doc.add_heading("Working Hours", level=1)
doc.add_paragraph(
    "Office working hours are 9:00 AM to 5:00 PM."
)
doc.add_paragraph(
    "Lunch break is from 1:00 PM to 2:00 PM."
)

doc.add_heading("Employee Support", level=1)
doc.add_paragraph(
    "Employees can contact HR for questions about benefits and policies."
)

table = doc.add_table(rows=1, cols=2)
table.style = "Table Grid"

table.rows[0].cells[0].text = "Policy"
table.rows[0].cells[1].text = "Details"

rows = [
    ("Casual Leave", "12 days per year"),
    ("Maximum Leave Per Request", "5 consecutive days"),
    ("Office Hours", "9 AM to 5 PM"),
    ("Lunch Break", "1 PM to 2 PM")
]

for policy, details in rows:
    cells = table.add_row().cells
    cells[0].text = policy
    cells[1].text = details

doc.save(docx_path)

print("DOCX created:", docx_path)


# ==========================================
# 3. CREATE EXCEL WORKBOOK WITH TWO SHEETS
# ==========================================

excel_path = "data/exports/hr_enterprise_data.xlsx"

employees = pd.DataFrame([
    {
        "emp_id": 101,
        "name": "Arun",
        "department": "IT",
        "role": "Employee"
    },
    {
        "emp_id": 102,
        "name": "Priya",
        "department": "HR",
        "role": "HR"
    },
    {
        "emp_id": 103,
        "name": "Kumar",
        "department": "Finance",
        "role": "Employee"
    },
    {
        "emp_id": 104,
        "name": "Divya",
        "department": "IT",
        "role": "Employee"
    }
])

leave_records = pd.DataFrame([
    {
        "emp_id": 101,
        "leave_type": "Casual",
        "total_days": 12,
        "used_days": 4,
        "balance": 8
    },
    {
        "emp_id": 102,
        "leave_type": "Casual",
        "total_days": 12,
        "used_days": 6,
        "balance": 6
    },
    {
        "emp_id": 103,
        "leave_type": "Casual",
        "total_days": 12,
        "used_days": 3,
        "balance": 9
    },
    {
        "emp_id": 104,
        "leave_type": "Casual",
        "total_days": 12,
        "used_days": 5,
        "balance": 7
    }
])

with pd.ExcelWriter(excel_path, engine="openpyxl") as writer:
    employees.to_excel(
        writer,
        sheet_name="Employees",
        index=False
    )

    leave_records.to_excel(
        writer,
        sheet_name="LeaveBalances",
        index=False
    )

print("Excel workbook created:", excel_path)
print("Excel sheets: Employees, LeaveBalances")

print("\nAll assessment sample files created successfully.")
