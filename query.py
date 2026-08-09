import json

import faiss
import numpy as np
import torch

from sentence_transformers import (
    SentenceTransformer,
    CrossEncoder
)

from transformers import (
    AutoTokenizer,
    AutoModelForCausalLM,
    BitsAndBytesConfig
)


# ============================================================
# SETTINGS
# ============================================================

INDEX_PATH = "data/index.faiss"
CHUNKS_PATH = "data/chunks.json"

EMBEDDING_MODEL = "all-MiniLM-L6-v2"
RERANKER_MODEL = "cross-encoder/ms-marco-MiniLM-L-6-v2"
LLM_MODEL = "Qwen/Qwen3-4B-Instruct-2507"

# FAISS retrieves this many candidates
TOP_K = 5

# Reranker keeps the best number of chunks
RERANK_K = 3


# ============================================================
# LOAD FAISS INDEX
# ============================================================

print("Loading FAISS index...")

index = faiss.read_index(INDEX_PATH)

print("Vectors loaded:", index.ntotal)


# ============================================================
# LOAD CHUNKS
# ============================================================

print("Loading chunks...")

with open(CHUNKS_PATH, "r", encoding="utf-8") as file:
    chunks = json.load(file)

print("Chunks loaded:", len(chunks))


# ============================================================
# LOAD EMBEDDING MODEL
# ============================================================

print("Loading embedding model...")

embedding_model = SentenceTransformer(
    EMBEDDING_MODEL,
    device="cuda"
)

print("Embedding model loaded!")


# ============================================================
# LOAD RERANKER
# ============================================================

print("Loading reranker...")

reranker = CrossEncoder(
    RERANKER_MODEL,
    device="cuda"
)

print("Reranker loaded!")


# ============================================================
# LOAD QWEN
# ============================================================

print("Loading Qwen...")

quantization_config = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_quant_type="nf4",
    bnb_4bit_compute_dtype=torch.float16
)

tokenizer = AutoTokenizer.from_pretrained(
    LLM_MODEL
)

llm = AutoModelForCausalLM.from_pretrained(
    LLM_MODEL,
    quantization_config=quantization_config,
    device_map="auto"
)

print("Qwen loaded!")


# ============================================================
# FUNCTION: ANSWER ONE QUESTION
# ============================================================

def answer_question(question):

    # ========================================================
    # EMBED QUESTION
    # ========================================================

    question_embedding = embedding_model.encode(
        [question]
    )

    question_embedding = np.asarray(
        question_embedding,
        dtype="float32"
    )


    # ========================================================
    # FAISS SEARCH
    # ========================================================

    distances, indices = index.search(
        question_embedding,
        TOP_K
    )


    # ========================================================
    # GET FAISS CANDIDATES
    # ========================================================

    candidate_chunks = []

    for i in range(TOP_K):

        chunk_id = int(indices[0][i])

        chunk = chunks[chunk_id]

        candidate_chunks.append(chunk)


    # ========================================================
    # RERANK CANDIDATES
    # ========================================================

    print("\nReranking candidates...")

    pairs = []

    for chunk in candidate_chunks:

        pairs.append(
            [question, chunk["text"]]
        )

    rerank_scores = reranker.predict(
        pairs
    )


    # ========================================================
    # SORT BY RERANKER SCORE
    # ========================================================

    ranked_results = sorted(
        zip(
            rerank_scores,
            candidate_chunks
        ),
        key=lambda x: x[0],
        reverse=True
    )


    # ========================================================
    # SELECT BEST CHUNKS
    # ========================================================

    retrieved_chunks = [
        chunk
        for score, chunk in ranked_results[:RERANK_K]
    ]


    # ========================================================
    # DISPLAY FAISS RESULTS
    # ========================================================

    print("\n--- FAISS CANDIDATES ---")

    for i in range(TOP_K):

        chunk_id = int(indices[0][i])

        print(
            f"Result {i + 1}"
            f" | Distance: {distances[0][i]:.4f}"
            f" | PDF page: {chunks[chunk_id]['page']}"
        )


    # ========================================================
    # DISPLAY RERANKED RESULTS
    # ========================================================

    print("\n--- RERANKED SOURCES ---")

    for i, (score, chunk) in enumerate(
        ranked_results[:RERANK_K],
        start=1
    ):

        print(
            f"Result {i}"
            f" | Reranker score: {float(score):.4f}"
            f" | PDF page: {chunk['page']}"
        )

        print(
            chunk["text"][:500]
        )


    # ========================================================
    # BUILD CONTEXT FOR QWEN
    # ========================================================

    context_parts = []

    for chunk in retrieved_chunks:

        context_parts.append(
            f"[ABB IRC5 manual — PDF page {chunk['page']}]\n"
            f"{chunk['text']}"
        )

    context = "\n\n".join(
        context_parts
    )


    # ========================================================
    # BUILD QWEN PROMPT
    # ========================================================

    messages = [
        {
            "role": "system",
            "content": (
                "You are an industrial robotics document assistant. "
                "Answer ONLY from the provided ABB IRC5 manual context. "
                "Do not use outside knowledge. "
                "Do not guess or invent information. "
                "Preserve technical definitions exactly as stated "
                "in the provided context. "
                "If the context does not contain enough information "
                "to answer the question, clearly say so. "
                "Do not add unsupported technical details. "
                "Give a concise but complete answer. "
                "Mention the relevant PDF page when possible."
            )
        },
        {
            "role": "user",
            "content": (
                "Context from the ABB IRC5 manual:\n\n"
                f"{context}\n\n"
                "Question:\n"
                f"{question}"
            )
        }
    ]


    # ========================================================
    # APPLY CHAT TEMPLATE
    # ========================================================

    prompt = tokenizer.apply_chat_template(
        messages,
        tokenize=False,
        add_generation_prompt=True
    )


    # ========================================================
    # TOKENIZE
    # ========================================================

    inputs = tokenizer(
        prompt,
        return_tensors="pt"
    ).to(llm.device)


    # ========================================================
    # GENERATE ANSWER
    # ========================================================

    print("\n--- GENERATING ANSWER ---\n")

    with torch.inference_mode():

        outputs = llm.generate(
            **inputs,
            max_new_tokens=500,
            do_sample=False
        )


    # ========================================================
    # EXTRACT ONLY GENERATED TEXT
    # ========================================================

    answer = tokenizer.decode(
        outputs[0][inputs["input_ids"].shape[1]:],
        skip_special_tokens=True
    )


    # ========================================================
    # DISPLAY FINAL ANSWER
    # ========================================================

    print("--- FINAL ANSWER ---")
    print(answer)


    # ========================================================
    # DISPLAY SOURCES USED BY QWEN
    # ========================================================

    print("\n--- SOURCES ---")

    used_pages = sorted(
        set(
            chunk["page"]
            for chunk in retrieved_chunks
        )
    )

    for page in used_pages:

        print(
            f"ABB IRC5 manual — PDF page {page}"
        )


# ============================================================
# MAIN CHAT LOOP
# ============================================================

while True:

    question = input(
        "\nAsk a question (type 'exit' to quit): "
    )


    # ========================================================
    # EXIT BEFORE DOING ANY RAG WORK
    # ========================================================

    if question.strip().lower() in {
        "exit",
        "quit"
    }:

        print("Exiting...")
        break


    # ========================================================
    # IGNORE EMPTY INPUT
    # ========================================================

    if not question.strip():
        continue


    # ========================================================
    # PROCESS QUESTION
    # ========================================================

    answer_question(question)