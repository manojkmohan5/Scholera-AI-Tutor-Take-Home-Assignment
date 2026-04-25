from pydantic import BaseModel, Field
from fastapi import APIRouter, HTTPException

from app.rag.generator import generate_answer
from app.rag.retriever import retrieve_context
from app.rag.validator import validate_answer


router = APIRouter(tags=["query"])


class AskRequest(BaseModel):
    question: str = Field(..., min_length=3, description="Student question grounded in uploaded documents.")


@router.post("/ask")
def ask_question(payload: AskRequest) -> dict:
    question = payload.question.strip()
    retrieval_result = retrieve_context(question=question)

    if not retrieval_result["chunks"]:
        raise HTTPException(
            status_code=400,
            detail="No indexed course material found. Upload PDFs before asking questions.",
        )

    answer = generate_answer(question=question, chunks=retrieval_result["chunks"])
    final_answer = validate_answer(answer, retrieval_result["chunks"])

    return {
        "answer": final_answer,
        "sources": retrieval_result["sources"],
        "chunks_used": retrieval_result["chunks_used"],
    }

