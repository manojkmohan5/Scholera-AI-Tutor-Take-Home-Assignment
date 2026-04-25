from fastapi import APIRouter, File, HTTPException, UploadFile

from app.rag.ingestion import ingest_uploaded_files
from app.rag.settings import load_manifest


router = APIRouter(tags=["upload"])


@router.get("/documents")
def list_documents() -> dict:
    manifest = load_manifest()
    files = [entry["file_name"] for entry in manifest.get("files", {}).values()]
    return {"documents": sorted(set(files))}


@router.post("/upload")
async def upload_documents(files: list[UploadFile] = File(...)) -> dict:
    if not files:
        raise HTTPException(status_code=400, detail="Please upload at least one PDF.")

    invalid_files = [file.filename for file in files if not file.filename.lower().endswith(".pdf")]
    if invalid_files:
        raise HTTPException(
            status_code=400,
            detail=f"Only PDF uploads are supported right now. Invalid files: {invalid_files}",
        )

    result = await ingest_uploaded_files(files)
    return {
        "message": "Upload complete.",
        "ingested_files": result["ingested_files"],
        "skipped_files": result["skipped_files"],
        "total_chunks_added": result["total_chunks_added"],
    }
