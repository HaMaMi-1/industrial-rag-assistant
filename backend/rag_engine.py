import json

import faiss
import numpy as np
import torch



from pathlib import Path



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

BASE_DIR = Path(__file__).resolve().parent.parent

INDEX_PATH = BASE_DIR / "data" / "index.faiss"
CHUNKS_PATH = BASE_DIR / "data" / "chunks.json"

EMBEDDING_MODEL = "all-MiniLM-L6-v2"
RERANKER_MODEL = "cross-encoder/ms-marco-MiniLM-L-6-v2"
LLM_MODEL = "Qwen/Qwen3-4B-Instruct-2507"

# FAISS retrieves this many candidates
TOP_K = 8

# Reranker keeps the best chunks
RERANK_K = 5


# ============================================================
# LOAD FAISS INDEX
# ============================================================

print("Loading FAISS index...")

index = faiss.read_index(
    str(INDEX_PATH)
)

print(
    "Vectors loaded:",
    index.ntotal
)


# ============================================================
# LOAD CHUNKS
# ============================================================

print("Loading chunks...")

with open(
    CHUNKS_PATH,
    "r",
    encoding="utf-8"
) as file:

    chunks = json.load(file)

print(
    "Chunks loaded:",
    len(chunks)
)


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
# RAG FUNCTION
# ============================================================

def answer_question(
    question,
    history=None
):

    # --------------------------------------------------------
    # INITIALIZE HISTORY
    # --------------------------------------------------------

    if history is None:

        history = []
    print("\n--- HISTORY RECEIVED ---")
    print(history)    


    # ========================================================
    # BUILD RETRIEVAL QUERY
    # ========================================================

    recent_user_questions = []

    for message in history[-6:]:

        if message.get("role") == "user":

            recent_user_questions.append(
                message.get(
                    "content",
                    ""
                )
            )


    recent_user_questions.append(
        question
    )


    retrieval_query = " ".join(
        recent_user_questions
    )


    # ========================================================
    # EMBED QUESTION
    # ========================================================

    question_embedding = embedding_model.encode(
        [retrieval_query]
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

        chunk_id = int(
            indices[0][i]
        )

        candidate_chunks.append(
            chunks[chunk_id]
        )


    # ========================================================
    # RERANK CANDIDATES
    # ========================================================

    pairs = []

    for chunk in candidate_chunks:

        pairs.append(
         [
            retrieval_query,
            chunk["text"]
        ]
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
        for score, chunk
        in ranked_results[:RERANK_K]
    ]

    print("\n--- DEBUG RETRIEVAL ---")

    print("Retrieval query:")
    print(retrieval_query)

    print("\nReranked pages:")

    for i, (score, chunk) in enumerate(
        ranked_results[:RERANK_K],
        start=1
    ):
        print(
            f"{i}. Page {chunk['page']} "
            f"| Score: {float(score):.4f}"
        )


    # ========================================================
    # BUILD CONTEXT
    # ========================================================

    context_parts = []

    for chunk in retrieved_chunks:

        context_parts.append(
            f"--- SOURCE {len(context_parts) + 1} ---\n"
            f"PDF page: {chunk['page']}\n"
            f"{chunk['text']}"
        )


    context = "\n\n".join(
        context_parts
    )


    # ========================================================
    # BUILD QWEN MESSAGES
    # ========================================================

    messages = [

        {
            "role": "system",

            "content": (
                "You are an industrial robotics technical assistant. "

                "Answer ONLY from the provided ABB IRC5 manual context. "

                "Do not use outside knowledge. "
                "Do not guess or infer missing technical information. "

                "IMPORTANT: Preserve technical definitions exactly as "
                "supported by the manual. Do not swap, reverse, or "
                "reinterpret definitions, categories, values, or "
                "relationships. "

                "When the context defines multiple related concepts, "
                "compare them directly using the wording and facts "
                "provided in the context. "

                "If the context is insufficient, explicitly say that "
                "the provided manual context is insufficient. "

                "Before answering, verify that every technical claim "
                "is supported by the retrieved context. "

                "Keep the answer concise and technically precise. "
                "Mention the relevant PDF page when available."
            )
        }

    ]


    # ========================================================
    # ADD CONVERSATION HISTORY
    # ========================================================

    for message in history[-6:]:

        role = message.get(
            "role"
        )

        content = message.get(
            "content",
            ""
        )


        if role in [
            "user",
            "assistant"
        ]:

            messages.append(
                {
                    "role": role,
                    "content": content
                }
            )


    # ========================================================
    # ADD CURRENT QUESTION + CONTEXT
    # ========================================================

    messages.append(

        {
            "role": "user",

            "content": (

                "Context from the ABB IRC5 "
                "manual:\n\n"

                f"{context}\n\n"

                "Current question:\n"

                f"{question}"
            )
        }

    )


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
    ).to(
        llm.device
    )


    # ========================================================
    # GENERATE ANSWER
    # ========================================================

    with torch.inference_mode():

        outputs = llm.generate(

            **inputs,

            max_new_tokens=500,

            do_sample=False
        )


    # ========================================================
    # EXTRACT ANSWER
    # ========================================================

    answer = tokenizer.decode(

        outputs[0][
            inputs["input_ids"].shape[1]:
        ],

        skip_special_tokens=True
    )


    # ========================================================
    # SELECT PRIMARY SOURCES
    # ========================================================

    primary_sources = sorted(

        set(

            chunk["page"]

            for score, chunk
            in ranked_results[:2]

        )

    )


    # ========================================================
    # RETURN RESULT
    # ========================================================

    return {

        "answer": answer,

        "sources": primary_sources

    }