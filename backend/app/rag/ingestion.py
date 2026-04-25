from __future__ import annotations

import hashlib
import re
from pathlib import Path

import faiss
import fitz
from fastapi import UploadFile
from llama_index.core import Document, Settings, StorageContext, VectorStoreIndex, load_index_from_storage
from llama_index.core.node_parser import SentenceSplitter
from llama_index.embeddings.huggingface import HuggingFaceEmbedding
from llama_index.vector_stores.faiss import FaissVectorStore

from app.rag.settings import (
    CHUNK_OVERLAP,
    CHUNK_SIZE,
    EMBED_MODEL_NAME,
    FAISS_DIR,
    RAW_DOCS_DIR,
    ensure_directories,
    load_manifest,
    save_manifest,
)


_embed_model = None


def get_embed_model() -> HuggingFaceEmbedding:
    global _embed_model
    if _embed_model is None:
        _embed_model = HuggingFaceEmbedding(
            model_name=EMBED_MODEL_NAME,
            query_instruction="Represent this sentence for searching relevant passages: "
        )
    return _embed_model


def _build_storage_context() -> StorageContext:
    ensure_directories()
    if (FAISS_DIR / "default__vector_store.json").exists():
        vector_store = FaissVectorStore.from_persist_dir(str(FAISS_DIR))
    else:
        vector_store = FaissVectorStore(faiss_index=faiss.IndexFlatL2(768))

    if (FAISS_DIR / "docstore.json").exists():
        return StorageContext.from_defaults(vector_store=vector_store, persist_dir=str(FAISS_DIR))

    return StorageContext.from_defaults(vector_store=vector_store)


def _load_or_create_index() -> VectorStoreIndex:
    storage_context = _build_storage_context()
    embed_model = get_embed_model()
    splitter = SentenceSplitter(chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP)
    Settings.embed_model = embed_model
    Settings.text_splitter = splitter

    if (FAISS_DIR / "docstore.json").exists():
        return load_index_from_storage(storage_context=storage_context, embed_model=embed_model)
    return VectorStoreIndex(nodes=[], storage_context=storage_context, embed_model=embed_model)


def _hash_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _lecture_id_from_filename(file_name: str) -> str:
    stem = Path(file_name).stem.lower()
    cleaned = re.sub(r"[^a-z0-9]+", "_", stem).strip("_")
    return cleaned or "lecture"


def _extract_documents(file_path: Path) -> list[Document]:
    pdf = fitz.open(file_path)
    documents: list[Document] = []

    for page_index, page in enumerate(pdf, start=1):
        page_text = page.get_text("text").strip()
        if not page_text:
            continue

        documents.append(
            Document(
                text=page_text,
                metadata={
                    "lecture_id": _lecture_id_from_filename(file_path.name),
                    "page": page_index,
                    "source_file": file_path.name,
                },
            )
        )

    pdf.close()
    return documents


async def ingest_uploaded_files(files: list[UploadFile]) -> dict:
    ensure_directories()
    manifest = load_manifest()
    ingested_files: list[str] = []
    skipped_files: list[str] = []
    total_chunks_added = 0

    index = _load_or_create_index()
    splitter = SentenceSplitter(chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP)

    for upload in files:
        content = await upload.read()
        file_hash = _hash_bytes(content)

        if file_hash in manifest["files"]:
            skipped_files.append(upload.filename)
            continue

        target_path = RAW_DOCS_DIR / upload.filename
        target_path.write_bytes(content)
        page_documents = _extract_documents(target_path)

        if not page_documents:
            skipped_files.append(upload.filename)
            continue

        nodes = splitter.get_nodes_from_documents(page_documents)
        index.insert_nodes(nodes)

        manifest["files"][file_hash] = {
            "file_name": upload.filename,
            "lecture_id": _lecture_id_from_filename(upload.filename),
            "chunks_added": len(nodes),
        }
        ingested_files.append(upload.filename)
        total_chunks_added += len(nodes)

    index.storage_context.persist(persist_dir=str(FAISS_DIR))
    save_manifest(manifest)

    return {
        "ingested_files": ingested_files,
        "skipped_files": skipped_files,
        "total_chunks_added": total_chunks_added,
    }
