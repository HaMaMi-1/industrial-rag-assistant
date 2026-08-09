from pypdf import PdfReader
from sentence_transformers import SentenceTransformer

# 1. Read PDF
pdf_path = "documents/ABB Manual.pdf"
reader = PdfReader(pdf_path)

full_text = ""

for page in reader.pages:
    text = page.extract_text()

    if text:
        full_text += text + "\n"

# 2. Create chunks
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

# 3. Load embedding model
model = SentenceTransformer(
    "all-MiniLM-L6-v2",
    device="cuda"
)

# 4. Create embeddings for all chunks
embeddings = model.encode(chunks)

print("Embeddings shape:", embeddings.shape)