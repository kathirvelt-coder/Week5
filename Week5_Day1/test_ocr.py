
from pdf2image import convert_from_path
import pytesseract

PDF_PATH = "data/scanned_policy.pdf"

POPPLER_PATH = (
    r"C:\Users\LENOVO\Downloads\Release-26.09.0-0 (1)"
    r"\poppler-26.09.0\Library\bin"
)

# Convert the first PDF page into an image
images = convert_from_path(
    PDF_PATH,
    dpi=300,
    first_page=1,
    last_page=1,
    poppler_path=POPPLER_PATH
)

# Read text from the image using Tesseract
text = pytesseract.image_to_string(images[0], lang="eng")

print("OCR EXTRACTED TEXT:")
print("-------------------")
print(text)
