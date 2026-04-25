# Scholera AI Tutor: Master System Workflow

This is the definitive technical workflow for the Scholera AI Tutor, accurately reflecting the multi-stage RAG pipeline and the local inference engine.

---

## 1. Unified System Architecture
The following diagram represents the properly aligned, high-fidelity architecture of the Scholera platform.

===========================================================================
                    SCHOLERA AI TUTOR: SYSTEM ARCHITECTURE
===========================================================================

[ CLIENT LAYER ]
    |-- React Dashboard (Vite)
    |-- Message State Management
    |-- PDF Upload UI
    +------------------------> (1) API Requests (Query/Upload)

[ APPLICATION LAYER (FastAPI) ]
    |-- REST Gateway (main.py)
    |-- RAG Pipeline Orchestrator (LlamaIndex)
    |-- Ingestion Manager (ingestion.py)
    |-- Semantic Search (retriever.py)
    +------------------------> (2) Orchestrates Processing

[ INTELLIGENCE LAYER (Local AI) ]
    |-- Inference Engine: Hugging Face Transformers
    |-- Embeddings: BGE-Base-EN (768-dim)
    |-- Generator: TinyLlama-1.1B-Chat
    |-- Runtime: PyTorch / Torch-Direct
    +------------------------> (3) Local Inference (No Cloud)

[ KNOWLEDGE BASE (Local Storage) ]
    |-- Vector Index: FAISS (Facebook AI Similarity Search)
    |-- Document Storage: Local PDF Repository
    |-- Tracking: JSON Ingestion Manifest
    +------------------------> (4) Data Persistence

===========================================================================
DATA FLOW: Upload -> Extract -> Chunk -> Embed -> Index -> Query -> Retrieve
===========================================================================


---

## 2. Phase-by-Phase Process

### Phase I: Knowledge Ingestion (Data Foundation)
*   **Trigger**: User uploads a lecture PDF.
*   **Mechanism**: **PyMuPDF (fitz)** extracts text while the **SentenceSplitter** creates contextual chunks of 800 tokens.
*   **Vectorization**: The **BGE-Base** model transforms text into semantic coordinates.
*   **Persistence**: Data is saved in a **FAISS** index and a JSON manifest tracks processed files by their SHA-256 hashes to prevent duplicates.

### Phase II: Semantic Retrieval (Context Discovery)
*   **Trigger**: User asks a question in the chat.
*   **Mechanism**: The question is embedded using the same BGE model.
*   **Search**: A semantic similarity search is performed against the FAISS index to find the **Top 6 most relevant chunks**.
*   **Metadata**: Source IDs and page numbers are carried through this phase to ensure traceability.

### Phase III: Grounded Generation (LLM Synthesis)
*   **Mechanism**: The retrieved context and the user question are injected into a specialized **System Prompt**.
*   **Inference**: The **TinyLlama-1.1B-Chat** model runs locally via **Transformers + PyTorch**.
*   **Constraint**: The model is strictly instructed: *"Explain clearly using ONLY the provided excerpts. Do not use outside knowledge."*
*   **Outcome**: A draft response is generated that attempts to bridge the gap between the student's question and the course material.

### Phase IV: Validation & Delivery (Safety & UI)
*   **Safety Check**: The response is passed to the **Validator (`validator.py`)**. 
*   **Grounding Audit**: The system calculates the token overlap ratio between the response and the source chunks.
    - **Requirement**: Each sentence must have **>25% overlap** with the source text.
*   **Final Output**: 
    - If valid: The response is sent to the React UI along with the identified **Source Tags**.
    - If invalid: A fallback message is triggered: *"I don't have enough information in the course materials."*

---

## 3. Technical Summary Table
| Component | Implementation | Primary Role |
| :--- | :--- | :--- |
| **Parsing** | PyMuPDF | Robust extraction from lecture PDFs |
| **Orchestration** | LlamaIndex | Managing data connectors and retrieval logic |
| **Embeddings** | BGE-Base | Semantic representation of academic concepts |
| **Vector DB** | FAISS | High-speed local similarity search |
| **Generation** | Qwen2.5-1.5B-Instruct | Local, compact, and efficient text synthesis |
| **Inference** | Transformers / Torch | GPU/CPU hardware acceleration |
| **Frontend** | React / Next.js | Premium, dark-mode educational dashboard |

---

> [!IMPORTANT]
> **Total Privacy**: Since the entire pipeline—from PDF parsing to LLM generation—runs locally via PyTorch and FAISS, no sensitive student data or lecture notes ever leave the user's machine.
