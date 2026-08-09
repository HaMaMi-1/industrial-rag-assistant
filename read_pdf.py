from pypdf import PdfReader

pdf_path = "documents/ABB manual.pdf"

reader = PdfReader(pdf_path)

print("Number of pages:", len(reader.pages))

for page_number, page in enumerate(reader.pages):
    text = page.extract_text()

    print(f"\n--- Page {page_number + 1} ---")
    print(text)