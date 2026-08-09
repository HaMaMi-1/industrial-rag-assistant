from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from backend.rag_engine import answer_question


# ============================================================
# CREATE API
# ============================================================

app = FastAPI(
    title="Industrial RAG API",
    description="ABB IRC5 industrial manual question-answering API",
    version="1.0.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================================
# REQUEST MODEL
# ============================================================

class QuestionRequest(BaseModel):

    question: str
    history: list[dict] = []


# ============================================================
# ROOT ENDPOINT
# ============================================================

@app.get("/")
def root():

    return {
        "message": "Industrial RAG API is running"
    }


# ============================================================
# QUESTION ENDPOINT
# ============================================================

@app.post("/ask")
def ask_question(request: QuestionRequest):

    result = answer_question(
        request.question,
        request.history 
    )

    return result