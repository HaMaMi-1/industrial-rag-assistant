import json
from pathlib import Path

import faiss
import numpy as np
from pypdf import PdfReader
from sentence_transformers import SentenceTransformer


# ============================================================
# SETTINGS
# ============================================================

PDF_FOLDER = Path("documents")
DATA_FOLDER = Path("data")

CHUNK_SIZE = 3000
OVERLAP = 300

EMBEDDING_MODEL = "all-MiniLM-L6-v2"


# ============================================================
# FIND PDF
# ============================================================

pdf_files = list(PDF_FOLDER.glob("*.pdf"))

if len(pdf_files) == 0:
    raise FileNotFoundError(
        "No PDF found inside the documents folder."
    )

if len(pdf_files) > 1:
    raise RuntimeError(
        "More than one PDF found. Keep only one PDF for now."
    )

pdf_path = pdf_files[0]

print("Using PDF:", pdf_path)


# ============================================================
# CREATE DATA FOLDER
# ============================================================

DATA_FOLDER.mkdir(exist_ok=True)


# ============================================================
# READ PDF AND CREATE CHUNKS
# ============================================================

reader = PdfReader(str(pdf_path))

chunks = []

for page_number, page in enumerate(reader.pages, start=1):

    text = page.extract_text()

    if not text:
        continue

    start = 0

    while start < len(text):

        end = start + CHUNK_SIZE

        chunk = text[start:end].strip()

        if chunk:
            chunks.append({
                "id": len(chunks),
                "text": chunk,
                "page": page_number
            })

        start = end - OVERLAP


print("Number of chunks:", len(chunks))


# ============================================================
# LOAD EMBEDDING MODEL
# ============================================================

print("Loading embedding model...")

embedding_model = SentenceTransformer(
    EMBEDDING_MODEL,
    device="cuda"
)


# ============================================================
# CREATE EMBEDDINGS
# ============================================================

texts = [chunk["text"] for chunk in chunks]

print("Creating embeddings...")

embeddings = embedding_model.encode(
    texts,
    show_progress_bar=True
)

embeddings = np.asarray(
    embeddings,
    dtype="float32"
)

print("Embeddings shape:", embeddings.shape)


# ============================================================
# CREATE FAISS INDEX
# ============================================================

dimension = embeddings.shape[1]

index = faiss.IndexFlatL2(dimension)

index.add(embeddings)

print("Vectors stored in FAISS:", index.ntotal)


# ============================================================
# SAVE FAISS INDEX
# ============================================================

index_path = DATA_FOLDER / "index.faiss"

faiss.write_index(
    index,
    str(index_path)
)

print("FAISS index saved:", index_path)


# ============================================================
# SAVE CHUNKS + PAGE NUMBERS
# ============================================================

chunks_path = DATA_FOLDER / "chunks.json"

with open(
    chunks_path,
    "w",
    encoding="utf-8"
) as file:

    json.dump(
        chunks,
        file,
        ensure_ascii=False,
        indent=2
    )

print("Chunks saved:", chunks_path)


# ============================================================
# SAVE METADATA
# ============================================================

metadata = {
    "document": pdf_path.name,
    "embedding_model": EMBEDDING_MODEL,
    "vector_dimension": dimension,
    "chunk_size": CHUNK_SIZE,
    "overlap": OVERLAP,
    "number_of_chunks": len(chunks)
}

metadata_path = DATA_FOLDER / "metadata.json"

with open(
    metadata_path,
    "w",
    encoding="utf-8"
) as file:

    json.dump(
        metadata,
        file,
        indent=2
    )

print("Metadata saved:", metadata_path)

print("\nIndexing complete!")