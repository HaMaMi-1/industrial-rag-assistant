# Industrial RAG Assistant

An AI-powered question-answering system for querying industrial technical documentation using Retrieval-Augmented Generation (RAG).

The project is designed to answer questions from an ABB IRC5 industrial robot manual by retrieving relevant document sections and using a local language model to generate answers grounded in the retrieved context.

---

## Overview

Large technical manuals can contain hundreds of pages of information, making it difficult to quickly find specific details.

This project uses a Retrieval-Augmented Generation pipeline to allow users to ask questions in natural language.

Instead of asking the language model to answer entirely from its internal knowledge, the system:

1. Processes the technical document.
2. Splits it into smaller chunks.
3. Converts the chunks into vector embeddings.
4. Stores the embeddings in a FAISS index.
5. Retrieves relevant chunks for a user's question.
6. Reranks the retrieved results.
7. Provides the relevant context to a local LLM.
8. Generates an answer with source page references.

---

## Architecture

```text
                 Technical PDF
                      │
                      ▼
                PDF Extraction
                      │
                      ▼
                   Chunking
                      │
                      ▼
                 Embeddings
                      │
                      ▼
                 FAISS Index
                      │
                      │
                 User Question
                      │
                      ▼
              Query Embedding
                      │
                      ▼
              FAISS Retrieval
                      │
                      ▼
                  Reranking
                      │
                      ▼
              Relevant Context
                      │
                      ▼
                 Local LLM
                      │
                      ▼
                  Answer
                      │
                      ▼
                Web Interface
```

---

## Tech Stack

### Backend

- Python
- FastAPI
- FAISS
- Sentence Transformers / embedding model
- Local Qwen language model
- PyTorch

### Frontend

- HTML
- CSS
- JavaScript

### Retrieval Pipeline

- Vector similarity search
- FAISS
- Reranking
- Context-based generation

---

## Project Structure

```text
industrial-rag-assistant/
│
├── backend/
│   ├── api.py
│   └── rag_engine.py
│
├── frontend/
│   └── index.html
│   ├── streamlit_app.py
├── data/
│   ├── chunks.json
│   ├── index.faiss
│   └── metadata.json
│
├── chunk_pdf.py
├── embed.py
├── index.py
├── llm_test.py
├── query.py
├── rag.py
├── read_pdf.py
├── search.py
│
├── .gitignore
└── README.md
```

---

## How It Works

### 1. Document Processing

The technical manual is extracted and divided into smaller text chunks.

This makes it possible to retrieve specific sections instead of passing the entire document to the language model.

### 2. Embedding Generation

Each chunk is converted into a numerical vector representation using an embedding model.

These vectors represent the semantic meaning of the text.

### 3. FAISS Retrieval

The embeddings are stored in a FAISS vector index.

When a user asks a question, the question is converted into an embedding and compared against the stored document vectors.

The most relevant chunks are retrieved.

### 4. Reranking

The retrieved candidates are reranked to improve the ordering of the most relevant document sections.

### 5. LLM Generation

The highest-ranked document sections are provided as context to the local Qwen model.

The model generates an answer based on the retrieved manual content.

### 6. Web Interface

A browser-based interface allows users to submit questions and view:

- Generated answers
- Retrieved source pages
- Conversation history
- Loading/typing state
- Light and dark themes

It can be accessed through HTML and also the Streamlit library. We have different processes for both of them for the frontend. Please check below.
---

## Running the Project

### 1. Clone the repository

```bash
git clone https://github.com/HaMaMi1/industrial-rag-assistant.git
cd industrial-rag-assistant
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

Install the required Python packages used by the project.

```bash
pip install -r requirements.txt
```

> A `requirements.txt` file should be added to the repository if the project is intended to be easily reproducible on another machine.

### 4. Prepare the document

The source technical manual is kept outside the Git repository.

Place the document in the appropriate local `documents/` directory.

The `documents/` directory is ignored by Git because the source manual is not distributed with this repository.

### 5. Build the retrieval data

Run the document-processing and embedding scripts used by the project to generate:

```text
data/
├── chunks.json
├── index.faiss
└── metadata.json
```

These files contain the processed retrieval data.

### 6. Start the backend

Run the FastAPI application:

```bash
uvicorn backend.api:app --reload
```

The API will normally be available at:

```text
http://127.0.0.1:8000
```

### 7. Open the frontend
### Streamlit Interface

A Streamlit-based alternative frontend is also included in:

`frontend/streamlit_app.py`

The Streamlit interface provides:

- Chat-style interface
- Dark/light mode
- Animated UI
- Suggested questions
- Conversation history
- Source references
- FastAPI backend integration

To run the Streamlit interface:

`streamlit run frontend/streamlit_app.py`

The Streamlit application will normally be available at:

`http://localhost:8501`

The Streamlit interface and the custom `index.html` interface are two alternative frontends that use the same FastAPI backend and RAG pipeline.


### HTML Interface
Open:

```text
frontend/index.html
```

in a browser.

The frontend sends questions to:

```text
POST /ask
```

and displays the generated answer and source references.

---

## Example Questions

The system can answer questions such as:

```text
What is a protective stop?

What is stop category 0?

What is an emergency stop?

How is protective stop different from emergency stop?

What is stop category 1?
```

The answers are generated using retrieved sections from the technical documentation.

---

## Current Retrieval Data

The current project contains:

- 364 indexed document chunks
- FAISS vector index
- Chunk metadata
- Retrieved PDF page references

The retrieval database is currently based on the ABB IRC5 technical manual used during development.

---

## Important Notes

### Source Documentation

The original technical manual is **not included in this repository**.

It is intentionally excluded through `.gitignore`.

Users should obtain and use documentation that they are authorized to use.

### Local Models

The language model and other large model files are not included in the repository.

They must be downloaded or configured separately.

### Hardware

Local LLM inference can require significant RAM/VRAM depending on the model and configuration.

Performance will vary depending on the hardware and model size.

---

## Limitations

This is an early version of the system.

Current limitations include:

- Answers depend on the quality of retrieved chunks.
- Retrieval errors can lead to incomplete answers.
- The system is currently focused on a specific technical manual.
- Model-generated answers can still contain inaccuracies.
- The frontend is currently a lightweight HTML/CSS/JavaScript application.
- Model and embedding configuration is currently tied to the development environment.

The system should therefore be treated as an information-retrieval assistant rather than an authoritative replacement for official technical documentation or safety procedures.

---

## Future Improvements

Possible future improvements include:

- Better document parsing
- Improved chunking strategies
- Hybrid keyword + semantic retrieval
- More advanced reranking
- Better citation handling
- Streaming LLM responses
- Conversation persistence
- Multiple document collections
- Document upload through the web interface
- Authentication
- Improved error handling
- Docker deployment
- Cloud deployment
- Automated evaluation and RAG benchmarks
- LangChain or LlamaIndex integration

---

## Project Goal

The goal of this project is to explore how modern AI systems can be applied to industrial technical documentation.

It combines:

**Document Processing + Embeddings + Vector Search + Reranking + LLMs + Web APIs + Frontend Development**

to create a practical technical-document question-answering system.

---

## License

This project does not currently include a license.

If you plan to distribute the code publicly, consider adding an appropriate open-source license.
