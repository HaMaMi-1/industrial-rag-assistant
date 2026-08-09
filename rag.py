import torch
import faiss
import numpy as np

from pypdf import PdfReader
from sentence_transformers import SentenceTransformer

from transformers import (
    AutoTokenizer,
    AutoModelForCausalLM,
    BitsAndBytesConfig
)


# ============================================================
# 1. READ PDF + CREATE PAGE-AWARE CHUNKS
# ============================================================

pdf_path = "documents/ABB Manual.pdf"

reader = PdfReader(pdf_path)

chunks = []
chunk_metadata = []

chunk_size = 3000
overlap = 300

for page_number, page in enumerate(reader.pages, start=1):

    text = page.extract_text()

    if not text:
        continue

    start = 0

    while start < len(text):

        end = start + chunk_size

        chunk = text[start:end]

        chunks.append(chunk)
        chunk_metadata.append({
            "page": page_number
        })

        start = end - overlap


print("Number of chunks:", len(chunks))


# ============================================================
# 2. LOAD EMBEDDING MODEL
# ============================================================

embedding_model = SentenceTransformer(
    "all-MiniLM-L6-v2",
    device="cuda"
)


# ============================================================
# 3. CREATE EMBEDDINGS
# ============================================================

embeddings = embedding_model.encode(chunks)

print("Embeddings shape:", embeddings.shape)


# ============================================================
# 4. CREATE FAISS INDEX
# ============================================================

dimension = embeddings.shape[1]

index = faiss.IndexFlatL2(dimension)

index.add(
    np.array(embeddings).astype("float32")
)

print("Vectors stored in FAISS:", index.ntotal)


# ============================================================
# 5. LOAD QWEN
# ============================================================

model_name = "Qwen/Qwen3-4B-Instruct-2507"

quantization_config = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_quant_type="nf4",
    bnb_4bit_compute_dtype=torch.float16
)

print("Loading Qwen tokenizer...")

tokenizer = AutoTokenizer.from_pretrained(
    model_name
)

print("Loading Qwen model...")

llm = AutoModelForCausalLM.from_pretrained(
    model_name,
    quantization_config=quantization_config,
    device_map="auto"
)

print("Qwen loaded!")


# ============================================================
# 6. USER QUESTION
# ============================================================

question = "What are the robot stopping functions?"


# ============================================================
# 7. EMBED QUESTION
# ============================================================

question_embedding = embedding_model.encode(
    [question]
)

question_embedding = np.array(
    question_embedding
).astype("float32")


# ============================================================
# 8. SEARCH FAISS
# ============================================================

number_of_results = 3

distances, indices = index.search(
    question_embedding,
    number_of_results
)


print("\n--- RETRIEVED SOURCES ---")

retrieved_chunks = []
sources = []

for i in range(number_of_results):

    chunk_index = indices[0][i]

    retrieved_chunks.append(
        chunks[chunk_index]
    )

    page_number = chunk_metadata[chunk_index]["page"]

    sources.append(page_number)

    print(
        f"\nResult {i + 1}"
        f" | Distance: {distances[0][i]:.4f}"
        f" | PDF page: {page_number}"
    )

    print(chunks[chunk_index][:500])


# ============================================================
# 9. BUILD CONTEXT
# ============================================================

context_parts = []

for i, chunk in enumerate(retrieved_chunks):

    page_number = sources[i]

    context_parts.append(
        f"[Source: ABB IRC5 manual, PDF page {page_number}]\n"
        f"{chunk}"
    )

context = "\n\n".join(context_parts)


# ============================================================
# 10. BUILD PROMPT
# ============================================================

messages = [
    {
    "role": "system",
    "content": (
        "You are an industrial robotics document assistant. "
        "Answer ONLY from the provided ABB IRC5 manual context. "

        "Follow these rules strictly:\n"
        "1. Do not use outside knowledge.\n"
        "2. Do not guess or infer technical definitions "
        "that are not explicitly supported by the context.\n"
        "3. Preserve the meaning of technical definitions exactly.\n"
        "4. If the context contains conflicting information, "
        "state the conflict instead of choosing one yourself.\n"
        "5. If the answer cannot be established from the context, "
        "say that the provided sections do not contain enough "
        "information.\n"
        "6. Give a concise, complete answer.\n"
        "7. Include the relevant PDF page number when possible."
    )
   },
    {
        "role": "user",
        "content": (
        f"Context from the ABB IRC5 manual:\n\n"
        f"{context}\n\n"
        f"Question:\n{question}"
     )
    }
]


# ============================================================
# 11. TOKENIZE
# ============================================================

prompt = tokenizer.apply_chat_template(
    messages,
    tokenize=False,
    add_generation_prompt=True
)

inputs = tokenizer(
    prompt,
    return_tensors="pt"
).to(llm.device)


# ============================================================
# 12. GENERATE ANSWER
# ============================================================

print("\n--- GENERATING ANSWER ---\n")

outputs = llm.generate(
    **inputs,
    max_new_tokens=500,
    do_sample=False
)


# ============================================================
# 13. EXTRACT ANSWER
# ============================================================

answer = tokenizer.decode(
    outputs[0][inputs["input_ids"].shape[1]:],
    skip_special_tokens=True
)


# ============================================================
# 14. DISPLAY FINAL ANSWER
# ============================================================

print("\n--- FINAL ANSWER ---")
print(answer)


# ============================================================
# 15. DISPLAY SOURCES
# ============================================================

print("\n--- SOURCES USED ---")

for page in sorted(set(sources)):
    print(f"ABB IRC5 manual — PDF page {page}")