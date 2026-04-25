from __future__ import annotations

from llama_index.core import Settings, StorageContext, VectorStoreIndex, load_index_from_storage
from llama_index.core.retrievers import VectorIndexRetriever
from llama_index.embeddings.huggingface import HuggingFaceEmbedding
from llama_index.vector_stores.faiss import FaissVectorStore

from app.rag.settings import EMBED_MODEL_NAME, FAISS_DIR, TOP_K


_embed_model = None


def get_embed_model() -> HuggingFaceEmbedding:
    global _embed_model
    if _embed_model is None:
        _embed_model = HuggingFaceEmbedding(
            model_name=EMBED_MODEL_NAME,
            query_instruction="Represent this sentence for searching relevant passages: "
        )
    return _embed_model


def _load_index() -> VectorStoreIndex | None:
    if not (FAISS_DIR / "docstore.json").exists():
        return None

    vector_store = FaissVectorStore.from_persist_dir(str(FAISS_DIR))
    storage_context = StorageContext.from_defaults(vector_store=vector_store, persist_dir=str(FAISS_DIR))
    Settings.embed_model = get_embed_model()
    return load_index_from_storage(storage_context=storage_context, embed_model=get_embed_model())


def retrieve_context(question: str, top_k: int = TOP_K) -> dict:
    index = _load_index()
    if index is None:
        return {"chunks": [], "sources": [], "chunks_used": 0}

    # Retrieve slightly more than top_k to allow for some filtering, 
    # but we will ultimately pick the best ones
    retriever = VectorIndexRetriever(index=index, similarity_top_k=max(top_k * 2, 10))
    raw_nodes = retriever.retrieve(question)

    # Sort strictly by score first (lowest distance is better for FAISS)
    raw_nodes = sorted(raw_nodes, key=lambda x: x.score or 0.0, reverse=False)

    selected = []
    for node_with_score in raw_nodes:
        selected.append(
            {
                "text": node_with_score.node.get_content(),
                "score": float(node_with_score.score or 0.0),
                "metadata": node_with_score.node.metadata or {},
            }
        )
        if len(selected) >= top_k:
            break

    sources = sorted({chunk["metadata"].get("lecture_id", "unknown") for chunk in selected})
    return {"chunks": selected, "sources": sources, "chunks_used": len(selected)}
