from pypdf import PdfReader

pdf_path = "documents/ABB Manual.pdf"

reader = PdfReader(pdf_path)

# Extract text from all pages
full_text = ""

for page in reader.pages:
    text = page.extract_text()

    if text:
        full_text += text + "\n"

print("Characters extracted:", len(full_text))

# Chunk settings
chunk_size = 3000
overlap = 300

chunks = []

start = 0

while start < len(full_text):
    end = start + chunk_size

    chunk = full_text[start:end]
    chunks.append(chunk)

    start = end - overlap

print("Number of chunks:", len(chunks))

# Look at the first chunk only
print("\n--- FIRST CHUNK ---")
print(chunks[0])