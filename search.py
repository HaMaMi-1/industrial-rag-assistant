from pypdf import PdfReader
from sentence_transformers import SentenceTransformer
import faiss
import numpy as np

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
model = SentenceTransformer("all-MiniLM-L6-v2")


# 4. Create embeddings
embeddings = model.encode(chunks)

print("Embeddings shape:", embeddings.shape)


# 5. Create FAISS index
dimension = embeddings.shape[1]

index = faiss.IndexFlatL2(dimension)

index.add(np.array(embeddings).astype("float32"))

print("Vectors stored in FAISS:", index.ntotal)


# 6. Test question
question = "What are the robot stopping functions?"

question_embedding = model.encode([question])

question_embedding = np.array(question_embedding).astype("float32")


# 7. Search for the 3 closest chunks
distances, indices = index.search(question_embedding, 3)


# 8. Display results
print("\n--- SEARCH RESULTS ---")

for i in range(3):
    chunk_index = indices[0][i]

    print(f"\nResult {i + 1}")
    print("Distance:", distances[0][i])
    print(chunks[chunk_index][:1000])