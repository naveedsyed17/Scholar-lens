from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db import get_db
from app.models.paper import Paper
from app.schemas import AskRequest, AskResponse
from app.services import rag

router = APIRouter(prefix="/api/qa", tags=["qa"])


@router.post("/ask", response_model=AskResponse)
def ask_question(payload: AskRequest, db: Session = Depends(get_db)):
    paper = db.query(Paper).filter(Paper.id == payload.paper_id).first()
    if not paper:
        raise HTTPException(404, "Paper not found")
    if paper.status != "ready":
        raise HTTPException(400, f"Paper is not ready yet (status: {paper.status})")

    result = rag.answer_question(db, payload.paper_id, payload.question)
    return result
