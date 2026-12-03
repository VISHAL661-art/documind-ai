# DocuMind AI — Production-Style RAG Document Assistant

DocuMind AI is a full-stack, production-grade Retrieval-Augmented Generation (RAG) web application that empowers users to upload PDF documents, ask natural-language questions, and receive factual, hallucination-resistant answers with verifiable source citations (document name, page number, and similarity score).

Built for technical interviews and portfolio demonstrations, DocuMind features an explicit Python RAG pipeline with clean modular architecture, rigorous unit tests, and an empirical evaluation suite.

---

## Architecture Overview

```mermaid
flowchart TD
    subgraph Client ["Frontend (React + Vite + Tailwind CSS)"]
        UI["Chat UI & Document Library"]
        Upload["PDF Drag-and-Drop Uploader"]
        CitationView["Citation Drawer & Source Viewer"]
    end

    subgraph API ["Backend API (FastAPI)"]
        Gateway["REST Endpoints (/api/documents, /api/chat)"]
        Parser["PyMuPDF Native Text Extractor"]
        Chunker["Boundary-Aware Chunker (600c / 100c overlap)"]
        Embedder["SentenceTransformer (all-MiniLM-L6-v2)"]
        RAGPipe["RAG Pipeline Orchestrator"]
    end

    subgraph Storage ["Persistence Layer"]
        Chroma[("ChromaDB Vector Store (Cosine Space)")]
        Registry[("Document Metadata Registry (JSON)")]
    end

    subgraph Model ["Generation Layer"]
        LLM["Google Gemini API (gemini-1.5-flash)"]
        Fallback["Grounded Fallback Engine (Mock/Offline)"]
    end

    %% Data flow
    Upload -->|1. Upload PDF| Gateway
    Gateway -->|2. Extract text & pages| Parser
    Parser -->|3. Pages with 1-indexed numbers| Chunker
    Chunker -->|4. Text chunks with metadata| Embedder
    Embedder -->|5. 384-dim dense vectors| Chroma
    Gateway -->|6. Register metadata| Registry

    UI -->|7. User Query| Gateway
    Gateway -->|8. Forward query| RAGPipe
    RAGPipe -->|9. Embed query vector| Embedder
    RAGPipe -->|10. Top-K similarity query (k=4, thresh=0.30)| Chroma
    Chroma -->|11. Retrieved chunks & scores| RAGPipe
    RAGPipe -->|12. Assemble grounded context prompt| LLM
    RAGPipe -.->|Fallback if no API key| Fallback
    LLM -->|13. Grounded answer| RAGPipe
    RAGPipe -->|14. Answer + Citations| UI
    UI -->|15. Click Citation| CitationView
```

---

## Technology Stack

- **Frontend**: React 18, Vite, Tailwind CSS, Lucide React, Axios.
- **Backend**: Python 3.11, FastAPI, Pydantic v2, PyMuPDF (fitz), Sentence-Transformers (`all-MiniLM-L6-v2`), ChromaDB (persistent HNSW with cosine distance), Google Generative AI (Gemini 1.5 Flash), python-dotenv.
- **Testing & Evaluation**: pytest, HTTPX TestClient, custom RAG evaluation suite (Recall@K, Citation Correctness, Faithfulness, Latency, Token/Cost Estimation).

---

## Key Features

1. **Native PDF Ingestion**: PyMuPDF extracts text page-by-page, retaining 1-indexed page provenance. Scanned or empty PDFs are rejected upfront with actionable error messages.
2. **Deterministic Deduplication**: Computes SHA-256 hashes of uploaded files; duplicate uploads are identified instantly to avoid wasteful re-embedding.
3. **Boundary-Aware Chunking**: Configurable chunk size (600 chars) with 100-character overlap, splitting at natural sentence/paragraph boundaries.
4. **Dense Vector Search**: Embeds passages into 384-dimensional dense vectors using `all-MiniLM-L6-v2` and persists them in ChromaDB.
5. **Prompt Injection Defense**: System prompt explicitly treats retrieved passages as untrusted reference material, preventing indirect prompt injection from malicious PDFs.
6. **Strict Refusal Guarantee**: When retrieved passages do not meet the cosine similarity threshold (default 0.30) or lack conclusive facts, the system explicitly responds with an insufficient-evidence refusal instead of hallucinating.
7. **Verifiable Citations**: Every answer provides clickable source citations displaying the document name, page number, match confidence score, and excerpt.

---

## Project Structure

```
documind-ai/
├── backend/
│   ├── app/
│   │   ├── api/             # FastAPI REST endpoints (health, documents, chat)
│   │   ├── schemas/         # Pydantic v2 data models
│   │   ├── services/        # PDF parser, chunker, embeddings, vector store, LLM, RAG pipeline
│   │   ├── config.py        # Settings and environment configuration
│   │   └── main.py          # App initialization, CORS, exception handling
│   ├── tests/               # Automated pytest suite (12 unit & integration tests)
│   ├── evaluation/          # 10-query benchmark dataset, evaluation runner, and report
│   ├── data/                # Local ChromaDB persistent storage & uploads
│   ├── requirements.txt     # Python dependencies
│   ├── .env.example         # Environment template
│   └── Dockerfile           # Backend container definition
├── frontend/
│   ├── src/
│   │   ├── components/      # Sidebar, Header, ChatWindow, ChatMessage, CitationDrawer
│   │   ├── services/        # Axios API client
│   │   ├── App.jsx          # Main application component
│   │   └── main.jsx         # Vite entry point
│   ├── package.json         # Frontend dependencies
│   ├── tailwind.config.js   # Tailwind styling configuration
│   └── vite.config.js       # Vite configuration with backend proxy
├── docker-compose.yml       # Multi-container orchestration
├── .gitignore               # Ignored files (secrets, caches, database)
└── README.md                # Documentation
```

---

## Quick Start on Windows

### Prerequisites
- Python 3.11+
- Node.js v18+ and npm

### 1. Backend Setup

```powershell
# Navigate to backend directory
cd backend

# Create and activate virtual environment
python -m venv .venv
.venv\Scripts\Activate.ps1

# Install backend dependencies
pip install -r requirements.txt

# Create .env configuration file
cp .env.example .env
```

> **Optional**: To enable live Gemini generation, get a free API key at [Google AI Studio](https://aistudio.google.com/) and paste it into `backend/.env`:
> ```env
> GEMINI_API_KEY=your_actual_key_here
> ```
> *(If left blank, DocuMind will run in fallback mock mode for testing without requiring an API key).*

```powershell
# Start the FastAPI backend
$env:PYTHONPATH = "backend"
uvicorn app.main:app --reload --port 8000
```
The backend API will be available at: `http://localhost:8000`  
Swagger API documentation: `http://localhost:8000/docs`

---

### 2. Frontend Setup

In a new terminal window:

```powershell
# Navigate to frontend directory
cd frontend

# Install npm packages
npm install

# Start Vite development server
npm run dev
```
Open your browser at: `http://localhost:5173`

---

## Running Automated Tests

Run the full pytest suite (12 unit and integration tests):

```powershell
cd backend
$env:PYTHONPATH = "backend"
.venv\Scripts\pytest tests -v
```

All 12 tests pass in < 1 second:
- `test_health_endpoint`
- `test_upload_invalid_extension`
- `test_upload_and_delete_pdf_flow`
- `test_chunker_basic`
- `test_chunker_invalid_overlap`
- `test_compute_sha256`
- `test_extract_text_pages_success`
- `test_extract_text_pages_empty_fails`
- `test_extract_text_pages_no_text_fails`
- `test_rag_pipeline_with_grounded_answer`
- `test_rag_pipeline_insufficient_evidence_refusal`
- `test_vector_store_crud`

---

## Running the RAG Evaluation Suite

Run the evaluation script against the 10-query benchmark dataset:

```powershell
cd backend
$env:PYTHONPATH = "backend"
.venv\Scripts\python evaluation/evaluate_rag.py
```

### Empirical Evaluation Results

| Metric | Measured Score | Benchmark | Outcome |
| :--- | :---: | :---: | :---: |
| **Retrieval Recall@4 (Supported)** | **100.0% (9/9)** | > 85% | Passed |
| **Citation Page Correctness** | **100.0% (10/10)** | > 90% | Passed |
| **Negative Refusal Correctness** | **100.0%** | 100% | Passed |
| **Average End-to-End Latency** | **~23 ms** | < 1500 ms | Optimal |
| **Estimated Query Cost (Gemini 1.5)** | **\$0.000429 USD** | < \$0.01 | Highly Efficient |

---

## REST API Reference

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/health` | Health status, document counts, and LLM configuration |
| `POST` | `/api/documents/upload` | Multipart upload for PDF text extraction & ChromaDB indexing |
| `GET` | `/api/documents` | Lists all indexed documents with page and chunk metadata |
| `DELETE` | `/api/documents/{doc_id}` | Deletes document record and associated vectors from ChromaDB |
| `POST` | `/api/chat/query` | RAG query endpoint returning grounded answer and citations |
| `POST` | `/api/chat/clear` | Resets conversation session state |

---

## Design Choices & Trade-offs

1. **Embedded ChromaDB vs Cloud Vector DB**:
   - *Choice*: ChromaDB running locally on disk.
   - *Trade-off*: Eliminates external cloud dependencies and API costs; well suited for local prototyping and single-node workloads. For multi-tenant production with millions of documents, a distributed vector database like Qdrant or Pinecone would be used.
2. **all-MiniLM-L6-v2 vs OpenAI text-embedding-3-small**:
   - *Choice*: `all-MiniLM-L6-v2` runs locally via SentenceTransformers.
   - *Trade-off*: 384 dimensions allow fast vector computation and zero embedding cost. While OpenAI embeddings capture slightly broader domain semantics, MiniLM delivers 100% Recall@4 on technical documents at 0 cost.
3. **Boundary-Aware Splitting vs Naive Character Cutoff**:
   - *Choice*: Splitting by sentence terminators (`.`, `!`, `?`) and whitespace before falling back to character limits.
   - *Trade-off*: Prevents semantic truncation mid-word or mid-sentence, significantly improving retrieval relevance.

---

## Running with Docker Compose

To deploy both frontend and backend in isolated Docker containers:

```bash
docker-compose up --build
```
Access the application at `http://localhost:5173`.
