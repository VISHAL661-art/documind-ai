# DocuMind AI — Production-Style RAG Document Assistant

**DocuMind AI** is a full-stack **Retrieval-Augmented Generation (RAG)** web application that lets users upload PDF documents, ask natural-language questions, and receive factual answers strictly grounded in document text—complete with **clickable source citations** (document name, page number, excerpt, and cosine similarity score), **insufficient-evidence refusal**, and **indirect prompt-injection defenses**.

Built for technical interviews and portfolio demonstrations, DocuMind AI separates PDF parsing, chunking, dense embeddings, ChromaDB vector search, LLM generation, automated `pytest` tests, and RAG evaluation into clean, modular Python and React components.

---

## Architecture Overview

```mermaid
flowchart TD
    subgraph Client["Frontend - React, Vite, Tailwind CSS"]
        UI["Chat UI & Document Library"]
        Upload["PDF Drag-and-Drop Uploader"]
        CitationView["Citation Drawer & Source Viewer"]
    end

    subgraph API["Backend API - FastAPI"]
        Gateway["REST Endpoints: /api/documents, /api/chat"]
        Parser["PyMuPDF Text Extractor"]
        Chunker["Boundary-Aware Chunker: 600 chars, 100 overlap"]
        Embedder["SentenceTransformer: all-MiniLM-L6-v2"]
        RAGPipe["RAG Pipeline Orchestrator"]
    end

    subgraph Storage["Persistence Layer"]
        Chroma[("ChromaDB Vector Store - Cosine Space")]
        Registry[("Document Metadata Registry - JSON")]
    end

    subgraph Model["Generation Layer"]
        LLM["Google Gemini API: gemini-3.5-flash-lite"]
        Fallback["Grounded Offline Fallback Engine"]
    end

    Upload -->|1. Upload PDF| Gateway
    Gateway -->|2. Extract text & page numbers| Parser
    Parser -->|3. 1-indexed pages| Chunker
    Chunker -->|4. Text chunks + metadata| Embedder
    Embedder -->|5. 384-dim dense vectors| Chroma
    Gateway -->|6. Save metadata| Registry

    UI -->|7. User Question| Gateway
    Gateway -->|8. Forward query| RAGPipe
    RAGPipe -->|9. Embed query| Embedder
    RAGPipe -->|10. Top-K similarity search| Chroma
    Chroma -->|11. Retrieved chunks & scores| RAGPipe
    RAGPipe -->|12. Grounded context prompt| LLM
    RAGPipe -.->|Fallback if no API key| Fallback
    LLM -->|13. Grounded answer| RAGPipe
    RAGPipe -->|14. Answer + Citations| UI
    UI -->|15. Click Citation| CitationView
```

---

## Technology Stack

- **Frontend:** React 18, Vite, Tailwind CSS, Axios, Lucide React
- **Backend:** Python 3.11, FastAPI, Pydantic v2, PyMuPDF (`pymupdf`), Sentence Transformers (`all-MiniLM-L6-v2`), ChromaDB (persistent HNSW cosine space), Google Gemini API (`gemini-3.5-flash-lite` with `gemini-flash-lite-latest` fallback), `python-dotenv`
- **Testing & Evaluation:** `pytest`, HTTPX `TestClient`, 10-query RAG evaluation benchmark (`evaluate_rag.py`)
- **Deployment:** Docker & Docker Compose

---

## How the RAG Pipeline Works

1. **PDF Extraction (`PyMuPDF`):** Extracts text page-by-page while preserving 1-indexed page numbers. Empty, encrypted, or image-only scanned PDFs without extractable text are rejected with clear error messages.
2. **Deduplication (`SHA-256`):** Hashes raw PDF bytes (`doc_id = sha256[:16]`) so re-uploading an identical file skips redundant chunking and embedding.
3. **Boundary-Aware Chunking:** Splits each page into **600-character chunks** with **100-character overlap**, snapping to sentence endings (`.`, `!`, `?`) or spaces so context is never cut mid-word. Each chunk stores `{chunk_id, doc_id, document_name, page_number, chunk_index}`.
4. **Dense Embeddings (`all-MiniLM-L6-v2`):** Converts chunks and queries into **384-dimensional normalized vectors** for semantic similarity search.
5. **Vector Search (`ChromaDB`):** Retrieves the top-$K$ chunks (default `top_k = 4`) above a configurable cosine similarity threshold (default `0.30`; relaxed for broad overview prompts like `"summarize"`).
6. **Grounded Generation & Guardrails (`Gemini`):**
   - Instructs the LLM to answer **only** from retrieved context passages and never invent citations.
   - Treats all document text as **untrusted passive data** to mitigate indirect prompt injection.
   - Explicitly refuses with an insufficient-evidence message when no relevant passages are found.

---

## Project Structure

```text
documind-ai/
├── backend/
│   ├── app/
│   │   ├── api/             # FastAPI routes (health.py, documents.py, chat.py)
│   │   ├── schemas/         # Pydantic v2 request/response models
│   │   ├── services/        # pdf_parser, chunker, embedding_service, vector_store, llm_service, rag_pipeline
│   │   ├── config.py        # Environment & RAG settings
│   │   └── main.py          # FastAPI entrypoint, CORS, exception handlers
│   ├── tests/               # 13 pytest unit & integration tests
│   ├── evaluation/          # 10-query benchmark dataset, evaluation script & report
│   ├── data/                # Local ChromaDB & uploads storage (gitignored)
│   ├── requirements.txt     # Python dependencies
│   ├── .env.example         # Environment variable template
│   └── Dockerfile           # Backend container definition
├── frontend/
│   ├── src/
│   │   ├── components/      # Header, Sidebar, ChatWindow, ChatMessage, CitationDrawer
│   │   ├── services/        # Axios API client
│   │   ├── App.jsx          # Main state & layout
│   │   └── main.jsx         # React mount point
│   ├── package.json         # Frontend dependencies
│   ├── tailwind.config.js   # Tailwind CSS configuration
│   └── vite.config.js       # Vite config with /api proxy to port 8000
├── docker-compose.yml       # Multi-container setup
├── .gitignore               # Excludes .env, .venv, node_modules, vector DB data
└── README.md
```

---

## How to Run in VS Code (Windows)

### Prerequisites
- **Python 3.11+**
- **Node.js v18+** and **npm**

### Step 1: Open in VS Code & One-Time Setup
Open the `documind-ai` folder in **VS Code** (`File → Open Folder...`), then open a VS Code terminal (`Ctrl + \``):

```powershell
# 1. Setup Backend
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Open `backend/.env` and add your free API key from [Google AI Studio](https://aistudio.google.com/):
```env
GEMINI_API_KEY=your_actual_gemini_api_key_here
GEMINI_MODEL=gemini-3.5-flash-lite
```
*(If `GEMINI_API_KEY` is left blank, DocuMind automatically runs in offline grounded-fallback mode so you can still test upload, chunking, ChromaDB retrieval, and citations.)*

```powershell
# 2. Setup Frontend
cd ..\frontend
npm install
```

---

### Step 2: Start Both Servers in VS Code
Open **two side-by-side PowerShell terminals** in VS Code (`+` icon in the Terminal panel):

**Terminal 1 — Backend (FastAPI):**
```powershell
cd backend
.\.venv\Scripts\uvicorn.exe app.main:app --reload --port 8000
```
- Backend API: `http://localhost:8000`
- Swagger API Docs: `http://localhost:8000/docs`

**Terminal 2 — Frontend (React + Vite):**
```powershell
cd frontend
npm run dev
```

### Step 3: Open in Browser & Test
1. Open **Chrome or Edge** at `http://localhost:5173` (or `Ctrl + Click` the URL printed in the frontend terminal).
2. Confirm the top status bar shows **`Backend Ready`** (green dot) and **`gemini-3.5-flash-lite`**.
3. Drag and drop any text-based PDF (for example, `backend/evaluation/CloudNative_AI_Architecture_Report.pdf`) into the sidebar.
4. Ask a question (e.g., `"Summarize the key points"` or a specific question about the PDF) and click any **citation pill** to inspect the exact source page, snippet, and similarity score.

---

## Running Tests & RAG Evaluation

Run from the `backend/` folder (or from the root with `$env:PYTHONPATH = "backend"`):

```powershell
# Run all 13 automated pytest unit & integration tests
cd backend
.\.venv\Scripts\pytest.exe tests -v

# Run the 10-question RAG evaluation benchmark
.\.venv\Scripts\python.exe evaluation/evaluate_rag.py
```

### Measured Benchmark Results (Offline Grounded Mode on 5-Page Synthetic Report)
- **Automated Tests (`pytest`):** 13/13 passed
- **Retrieval Recall@4 (Supported Queries):** 100.0% (9/9)
- **Citation Page Correctness:** 100.0% (10/10)
- **Negative Refusal on Out-of-Domain Query (Q10):** 100.0%
- **Average Retrieval Pipeline Latency:** ~23 ms per query
- *(Full details in `backend/evaluation/evaluation_report.md`.)*

---

## REST API Reference

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/health` | Backend health, document/vector counts, and active LLM model |
| `POST` | `/api/documents/upload` | Upload PDF, validate text, chunk, embed, and store in ChromaDB |
| `GET` | `/api/documents` | List all indexed documents and chunk/page counts |
| `DELETE` | `/api/documents/{doc_id}` | Delete a document and all its associated ChromaDB vectors |
| `POST` | `/api/chat/query` | Run RAG retrieval + grounded answer generation with citations |
| `POST` | `/api/chat/clear` | Reset active chat session state |

---

## Design Choices & Trade-offs

1. **Embedded ChromaDB vs. Cloud Vector DB:** Running ChromaDB locally on disk removes external DB setup and hosting costs for a single-node app; multi-tenant production scale would swap in a managed vector DB with per-user filtering.
2. **Local `all-MiniLM-L6-v2` vs. Paid Embedding API:** 384-dimensional local embeddings give fast, zero-cost semantic search with full offline reproducibility.
3. **Boundary-Aware Chunking vs. Fixed Character Cutoff:** Snapping chunk boundaries to sentences/spaces prevents broken words and preserves semantic meaning across overlapping windows.

---

## Running with Docker Compose

If you have Docker Desktop installed:

```powershell
docker compose up --build
```
Then open `http://localhost:5173`.

> **Security Note:** Never commit `backend/.env` to GitHub. Uploaded documents are treated as untrusted text by the system prompt, and this MVP is designed as a single-workspace assistant without multi-user authentication.
