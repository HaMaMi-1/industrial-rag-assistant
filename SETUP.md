# Setup Guide

This guide explains how to set up the Industrial RAG Assistant on a Windows machine.

---

## 1. Clone the Repository

```bash
git clone https://github.com/HaMaMi1/industrial-rag-assistant.git
cd industrial-rag-assistant
```

---

## 2. Create a Virtual Environment

Create a new Python virtual environment:

```powershell
python -m venv .venv
```

Activate it:

```powershell
.venv\Scripts\Activate.ps1
```

You should see `(.venv)` at the beginning of your terminal prompt.

---

## 3. Install PyTorch

This project uses PyTorch for local LLM inference.

Install a PyTorch version appropriate for your NVIDIA GPU and system configuration.

Use the official PyTorch installation instructions:

https://pytorch.org/get-started/locally/

After installation, verify that PyTorch can detect the GPU:

```powershell
python -c "import torch; print(torch.__version__); print(torch.cuda.is_available())"
```

For an NVIDIA GPU, the second output should normally be:

```text
True
```

---

## 4. Install Project Dependencies

Install the remaining project dependencies:

```powershell
pip install -r requirements.txt
```

---

## 5. Prepare the Document

The original technical manual is not included in the Git repository.

If you are authorized to use the manual, place it inside:

```text
documents/
```

For example:

```text
documents/
└── ABB Manual.pdf
```

The `documents/` directory is intentionally excluded from Git.

---

## 6. RAG Data

The repository already contains the generated retrieval data:

```text
data/
├── chunks.json
├── index.faiss
└── metadata.json
```

These files contain the processed document chunks, FAISS vector index, and metadata.

Therefore, you do not need to rebuild the index just to run the existing version of the application.

If the source document is changed or the index needs to be rebuilt, use the document-processing and embedding scripts included in the project.

---

## 7. Start the Backend

From the project root, activate the virtual environment and run:

```powershell
uvicorn backend.api:app --reload
```

The FastAPI backend should be available at:

```text
http://127.0.0.1:8000
```

---

## 8. Start the Frontend

Open:

```text
frontend/index.html
```

in a web browser.

The frontend communicates with the FastAPI backend through:

```text
POST /ask
```

---

## 9. Test the System

Try questions such as:

```text
What is a protective stop?

What is an emergency stop?

What is stop category 0?

What is stop category 1?

How is protective stop different from emergency stop?
```

The assistant should return an answer based on the retrieved technical documentation and display the relevant PDF page references.

---

## 10. Troubleshooting

### Backend does not start

Make sure the virtual environment is activated:

```powershell
.venv\Scripts\Activate.ps1
```

Then check that FastAPI and Uvicorn are installed:

```powershell
pip show fastapi
pip show uvicorn
```

---

### CUDA is not detected

Run:

```powershell
python -c "import torch; print(torch.cuda.is_available())"
```

If the result is:

```text
False
```

check the NVIDIA driver and install the appropriate PyTorch build for the system.

---

### ModuleNotFoundError

If you see an error such as:

```text
ModuleNotFoundError: No module named 'xyz'
```

make sure the virtual environment is activated and run:

```powershell
pip install -r requirements.txt
```

---

### Frontend cannot connect to the backend

Make sure the FastAPI server is running:

```powershell
uvicorn backend.api:app --reload
```

The backend should be available at:

```text
http://127.0.0.1:8000
```

---

## Important Notes

- Do not upload `.venv/` to GitHub.
- Do not upload API keys, passwords, or `.env` files.
- Do not upload large model weights.
- The `documents/` directory is excluded from Git.
- The original technical manual is not included in the repository.
- Local LLM performance depends on available CPU, RAM, GPU, and VRAM.
- The application is intended as a technical-document retrieval assistant and should not replace official safety documentation or procedures.