import os
import uuid
import traceback

from fastapi import APIRouter, UploadFile, File, HTTPException, BackgroundTasks, Depends
from sqlalchemy.orm import Session

from app.db import get_db
from app.config import settings
from app.models.paper import Paper
from app.models.chunk import Chunk
from app.models.extraction import Extraction
from app.schemas import PaperOut, PaperDetailOut
from app.services import pdf_parser, chunker, embeddings, extraction as extraction_service

router = APIRouter(prefix="/api/papers", tags=["papers"])


def _process_paper(paper_id: uuid.UUID, file_path: str):
    """Runs in the background after upload: parse -> chunk -> embed -> extract."""
    from app.db import SessionLocal

    db: Session = SessionLocal()
    try:
        paper = db.query(Paper).filter(Paper.id == paper_id).first()
        if not paper:
            return

        pages = pdf_parser.extract_pages(file_path)
        if not pages:
            paper.status = "failed"
            paper.error_message = "Could not extract any text from this PDF (it may be scanned/image-only)."
            db.commit()
            return

        paper.page_count = str(pdf_parser.get_page_count(file_path))

        # Chunk + embed
        raw_chunks = chunker.chunk_pages(pages)
        texts = [c[2] for c in raw_chunks]
        vectors = embeddings.embed_texts(texts)

        for (page_num, chunk_idx, text), vec in zip(raw_chunks, vectors):
            db.add(Chunk(paper_id=paper.id, page_num=page_num, chunk_index=chunk_idx, text=text, embedding=vec))
        db.commit()

        # Structured extraction
        data = extraction_service.extract_structured_info(pages)
        ext = Extraction(
            paper_id=paper.id,
            summary=data.get("summary"),
            problem=data.get("problem"),
            methodology=data.get("methodology"),
            dataset=data.get("dataset"),
            model=data.get("model"),
            results=data.get("results"),
            limitations=data.get("limitations"),
            future_work=data.get("future_work"),
        )
        db.add(ext)

        # Best-effort title = first line of first page, trimmed
        first_line = pages[0][1].split("\n")[0].strip()
        paper.title = first_line[:200] if first_line else paper.filename

        paper.status = "ready"
        db.commit()
    except Exception as e:
        db.rollback()
        paper = db.query(Paper).filter(Paper.id == paper_id).first()
        if paper:
            paper.status = "failed"
            paper.error_message = f"{type(e).__name__}: {str(e)[:500]}"
            db.commit()
        traceback.print_exc()
    finally:
        db.close()


@router.post("/upload", response_model=PaperOut)
def upload_paper(background_tasks: BackgroundTasks, file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(400, "Only PDF files are supported.")

    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    paper_id = uuid.uuid4()
    dest_path = os.path.join(settings.UPLOAD_DIR, f"{paper_id}.pdf")

    contents = file.file.read()
    size_mb = len(contents) / (1024 * 1024)
    if size_mb > settings.MAX_UPLOAD_MB:
        raise HTTPException(400, f"File too large ({size_mb:.1f}MB). Max is {settings.MAX_UPLOAD_MB}MB.")

    with open(dest_path, "wb") as f:
        f.write(contents)

    paper = Paper(id=paper_id, filename=file.filename, status="processing")
    db.add(paper)
    db.commit()
    db.refresh(paper)

    background_tasks.add_task(_process_paper, paper.id, dest_path)
    return paper


@router.get("", response_model=list[PaperOut])
def list_papers(db: Session = Depends(get_db)):
    return db.query(Paper).order_by(Paper.uploaded_at.desc()).all()


@router.get("/{paper_id}", response_model=PaperDetailOut)
def get_paper(paper_id: uuid.UUID, db: Session = Depends(get_db)):
    paper = db.query(Paper).filter(Paper.id == paper_id).first()
    if not paper:
        raise HTTPException(404, "Paper not found")

    ext = db.query(Extraction).filter(Extraction.paper_id == paper_id).first()
    result = PaperDetailOut.model_validate(paper)
    if ext:
        result.extraction = ext
    return result


@router.delete("/{paper_id}")
def delete_paper(paper_id: uuid.UUID, db: Session = Depends(get_db)):
    paper = db.query(Paper).filter(Paper.id == paper_id).first()
    if not paper:
        raise HTTPException(404, "Paper not found")
    db.delete(paper)
    db.commit()

    file_path = os.path.join(settings.UPLOAD_DIR, f"{paper_id}.pdf")
    if os.path.exists(file_path):
        os.remove(file_path)
    return {"ok": True}
