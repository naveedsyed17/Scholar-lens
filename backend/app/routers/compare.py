from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db import get_db
from app.models.paper import Paper
from app.models.extraction import Extraction
from app.schemas import CompareRequest, CompareResponse
from app.services import comparison

router = APIRouter(prefix="/api/compare", tags=["compare"])


@router.post("", response_model=CompareResponse)
def compare_papers(payload: CompareRequest, db: Session = Depends(get_db)):
    if len(payload.paper_ids) < 2:
        raise HTTPException(400, "Select at least 2 papers to compare.")
    if len(payload.paper_ids) > 4:
        raise HTTPException(400, "You can compare up to 4 papers at a time.")

    papers = db.query(Paper).filter(Paper.id.in_(payload.paper_ids)).all()
    if len(papers) != len(payload.paper_ids):
        raise HTTPException(404, "One or more papers not found.")

    # keep order consistent with the request
    papers_by_id = {p.id: p for p in papers}
    papers = [papers_by_id[pid] for pid in payload.paper_ids]

    not_ready = [p.filename for p in papers if p.status != "ready"]
    if not_ready:
        raise HTTPException(400, f"These papers aren't ready yet: {', '.join(not_ready)}")

    extractions = []
    for p in papers:
        ext = db.query(Extraction).filter(Extraction.paper_id == p.id).first()
        if not ext:
            raise HTTPException(400, f"No extraction found for paper: {p.filename}")
        extractions.append(ext)

    result = comparison.compare_papers(papers, extractions)
    return {
        "papers": papers,
        "field_comparison": result["field_comparison"],
        "narrative": result["narrative"],
    }
