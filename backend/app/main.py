from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes.query import router as query_router
from app.routes.upload import router as upload_router


app = FastAPI(
    title="Scholera AI Tutor",
    version="1.0.0",
    description="RAG-powered AI tutor grounded strictly in uploaded course materials.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(upload_router)
app.include_router(query_router)


@app.get("/health")
def health_check() -> dict:
    return {"status": "ok"}

