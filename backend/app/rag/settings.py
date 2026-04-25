from __future__ import annotations

import json
import os
from pathlib import Path

import torch
from dotenv import load_dotenv

load_dotenv()


BACKEND_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BACKEND_DIR / "data"
RAW_DOCS_DIR = DATA_DIR / "raw_docs"
DB_DIR = BACKEND_DIR / "db"
FAISS_DIR = DB_DIR / "faiss_index"
MANIFEST_PATH = DB_DIR / "ingestion_manifest.json"

CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "800"))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "100"))
TOP_K = int(os.getenv("TOP_K", "6"))

EMBED_MODEL_NAME = os.getenv("EMBED_MODEL_NAME", "BAAI/bge-base-en")
GENERATOR_MODEL_ID = os.getenv("GENERATOR_MODEL_ID", "TinyLlama/TinyLlama-1.1B-Chat-v1.0")


def ensure_directories() -> None:
    RAW_DOCS_DIR.mkdir(parents=True, exist_ok=True)
    FAISS_DIR.mkdir(parents=True, exist_ok=True)
    DB_DIR.mkdir(parents=True, exist_ok=True)


def get_torch_dtype() -> torch.dtype:
    return torch.float16 if torch.cuda.is_available() else torch.float32


def load_manifest() -> dict:
    ensure_directories()
    if not MANIFEST_PATH.exists():
        return {"files": {}}
    with MANIFEST_PATH.open("r", encoding="utf-8") as manifest_file:
        return json.load(manifest_file)


def save_manifest(manifest: dict) -> None:
    ensure_directories()
    with MANIFEST_PATH.open("w", encoding="utf-8") as manifest_file:
        json.dump(manifest, manifest_file, indent=2)
