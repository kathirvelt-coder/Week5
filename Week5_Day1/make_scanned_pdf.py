
import pymupdf

# Open the existing digital PDF
doc = pymupdf.open("data/policy.pdf")

# Convert page 1 into an image
page = doc[0]
pix = page.get_pixmap(dpi=200)
pix.save("data/scanned_page.png")

# Create a new PDF containing only the image
scanned = pymupdf.open()
new_page = scanned.new_page(
    width=page.rect.width,
    height=page.rect.height
)

new_page.insert_image(
    new_page.rect,
    filename="data/scanned_page.png"
)

scanned.save("data/scanned_policy.pdf")

doc.close()
scanned.close()

print("Scanned PDF created successfully!")
