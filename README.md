# Scholera AI Tutor Backend & Frontend

This repository implements **Feature A: AI Tutor** for the take-home assignment. The system ingests course PDFs, builds a persistent retrieval index, and answers student questions using only uploaded course material.

The unbuilt feature, **Feature B: Quiz Generator**, is documented later in this README and is designed to reuse the exact same ingestion and retrieval foundation.

## What this project does

- Accepts multiple PDF uploads
- Extracts and chunks document text (400-character chunks, 50-character overlap)
- Stores embeddings in a persistent FAISS index
- Retrieves relevant chunks for each question (TOP_K = 15)
- Generates answers from retrieved context only
- Returns source lecture labels with each answer
- Supports incremental ingestion, so newly uploaded files become available without rebuilding everything from scratch

## What this project does not do yet

- Deeply understand diagrams or images inside slides
- Reliably preserve complex formulas or notation-heavy layouts
- Provide exact inline citations down to sentence-span level
- Support PPT/PPTX ingestion in the current version

## Tech stack

### Backend

- FastAPI
- LlamaIndex
- FAISS
- Hugging Face Transformers
- PyMuPDF

### Frontend

- React with Vite
- Tailwind CSS
- Axios

## Models used

### Embedding model

- **Model:** `BAAI/bge-base-en`
- **Purpose:** Converts document chunks and user questions into vectors for semantic retrieval.
- **Why I chose it:** Solid English retrieval quality locally and practical for a document-grounded RAG pipeline. Note: Queries now use a specific `query_instruction` to drastically improve asymmetric semantic matching against the document chunks.

### Generation model

- **Current local demo model:** `Qwen/Qwen2.5-1.5B-Instruct`
- **Purpose:** Generates the final answer from retrieved chunks only.
- **Why I chose it:** Far more capable than smaller models like TinyLlama while still fitting on a typical workstation. It follows strict prompt constraints perfectly (e.g., saying "I don't have enough information" instead of hallucinating). 

### Important clarification

This project **does not use Local Model**.

It runs Hugging Face models **locally through the `transformers` library**:
- embeddings are loaded locally in Python
- the generation model is loaded locally in Python
- no external hosted LLM API is required for the main flow

## Plain-language architecture

The system has two parts:

1. A React frontend that handles upload and chat
2. A FastAPI backend that handles ingestion, retrieval, and generation

The flow is:
**User → Frontend → FastAPI → Retrieval pipeline → FAISS → Local Hugging Face model → Answer**

### Ingestion flow

When a professor uploads course PDFs:
1. The backend stores the raw files locally.
2. PyMuPDF extracts text page by page.
3. LlamaIndex chunks the extracted text into **400-character sections with 50-character overlap**.
4. Each chunk gets metadata (`lecture_id`, `page`, `source_file`).
5. `BAAI/bge-base-en` generates embeddings for those chunks.
6. The embeddings and metadata are stored in a persisted FAISS index.

This design means the system reads and processes the course material once during ingestion, so it does not need to reread the entire corpus for every new question.

### Retrieval flow

When a student asks a question:
1. The same embedding model embeds the question (using a query-specific instruction).
2. FAISS finds the **top 15 most similar chunk vectors** (sorted by lowest distance).
3. The backend formats these chunks into a contextual prompt. 

### Generation flow

After retrieval:
1. The backend passes the top 15 chunks (up to a 4000 token limit) to the Qwen generative model.
2. The generative model follows strict grounding instructions to ensure it only answers from the text provided.
3. If the answer isn't in the text, it falls back to stating it does not have enough information.

## How the models are integrated

### Embedding integration
`BAAI/bge-base-en` is used during ingestion to embed chunks, and during retrieval to embed queries. This keeps the retrieval space consistent. 

### Generation integration
`Qwen/Qwen2.5-1.5B-Instruct` is used after retrieval only. The model never sees the whole course corpus directly—it only sees the retrieved chunk context selected by FAISS.

## Relevant code

- Embedding + Ingestion: `backend/app/rag/ingestion.py`
- Retrieval: `backend/app/rag/retriever.py`
- Generation: `backend/app/rag/generator.py`
- Runtime config: `backend/app/rag/settings.py` and `backend/.env`

## Why I made these choices

- **FastAPI:** Keeps the backend small, easy to read, and fast to iterate on.
- **LlamaIndex + FAISS:** A practical local retrieval stack that handles chunking and persistence cleanly.
- **Chunk size 400 / TOP_K 15:** Smaller chunks ensure precision, but retrieving 15 of them gives the Qwen model a massive, reliable context window to find exact answers, avoiding hallucinations.
- **Model selection:** `Qwen2.5-1.5B-Instruct` is highly intelligent for its size and completely removes the looping and severe hallucination issues common in ~1B parameter models, without requiring heavy GPU requirements.

## Challenges Faced

During development, several critical challenges arose and were resolved:
- **Hardware Constraints & Model Selection (Changed Thrice):** Because the app was designed to run strictly locally without external APIs, finding the right model was difficult. We initially targeted `Mistral-7B`, then attempted using an Ollama integration, then tried `TinyLlama-1.1B`, and finally settled on `Qwen2.5-1.5B-Instruct`. We had to change the model three separate times because the larger models were far too slow and heavy for a smooth local CPU demo, while the smaller models hallucinated wildly. Qwen hit the perfect sweet spot for reasoning and local execution speed.
- **Retrieval Depth Limits (TOP_K):** We discovered a hardcoded `TOP_K=6` limit in the retrieval code. When asking highly specific metadata questions (like "What is the title of chapter 14?"), the exact snippet was landing at index 7 or 8 in the semantic search results. Because the backend stopped at index 6, the model was starved of the right context. We expanded this to `TOP_K=15` which, combined with Qwen's massive context window, guarantees the correct chunks are always sent to the generator.
- **Silent Prompt Truncation:** The generator model's tokenizer was originally configured with a strict `max_length=1792`. Because the expanded retrieved context was so large, the tokenizer silently truncated the user's question completely off the end of the prompt. Without seeing the question, the AI panicked and hallucinated random Python code snippets and quiz questions. Removing this truncation limit solved the issue entirely.
- **Asymmetric Semantic Search:** The `BAAI/bge-base-en` embedding model struggled to match short user questions with long document chunks. Adding the model's required `query_instruction` prefix drastically improved retrieval accuracy.
- **Numeric Hallucination due to Penalties:** When using greedy decoding, a `repetition_penalty` was initially added to prevent looping. However, this actively penalized the model for reusing numbers that appeared in the prompt. When asked about "Chapter 14", the model would intentionally guess "Chapter 15" to avoid the penalty. Disabling the penalty completely cured this behavior.
- **Port Conflicts:** The initial FastAPI setup on port `8000` conflicted with the local environment. Migrating the backend to `8001` and safely updating the React API endpoints resolved silent API failures.

## How Feature B would work from the same foundation

The quiz generator would reuse the exact same ingestion and retrieval pipeline.

1. Retrieve chunks for a requested lecture range, topic range, or full-course scope
2. Prompt the generation model to create grounded quiz questions from those chunks
3. Attach source metadata to each generated question
4. Optionally generate answer keys and explanations from the same evidence

This means both features use the same knowledge base. The difference is the prompt and output format, not the ingestion layer.

## Honest notes on what breaks

- PDF extraction is text-first. If a slide's key meaning lives in a diagram, chart, or image, this system will miss it.
- Formula-heavy content is imperfect because plain-text extraction can flatten math notation.
- Local generation is still the slowest part of the pipeline. CPU inference is noticeable on 1.5B parameter models.
- Retrieval quality will eventually degrade as the corpus grows unless reranking or hierarchical retrieval is added.

## What I would do differently

- Add a reranking stage after FAISS retrieval
- Add OCR or multimodal parsing for image-heavy slides
- Improve citations so answers point back to tighter page/chunk spans
- Move ingestion into a background job with progress reporting

## Local setup

These instructions are written for Windows PowerShell.

### Before you start
- Python `3.11`, `3.12`, or `3.13`
- Node.js `18+`
- npm
- Internet access for the first model download

### Important local runtime note
On first use, the backend will download the embedding and generation models from Hugging Face. The app should start locally in a few minutes, but the **first question** may take longer because the model has to download and warm up.

### 1. Backend setup

Open a terminal:
```powershell
cd "backend"
python -m venv .venv
.\.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

Start the backend (running on port 8001):
```powershell
python -m uvicorn app.main:app --host 127.0.0.1 --port 8001
```

### 2. Frontend setup

Open a second terminal:
```powershell
cd "frontend"
npm install
npm run dev -- --host 127.0.0.1 --port 5173
```

### 3. Open the app

- Frontend: [http://127.0.0.1:5173](http://127.0.0.1:5173)
- Backend docs: [http://127.0.0.1:8001/docs](http://127.0.0.1:8001/docs)