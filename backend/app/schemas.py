import uuid
from datetime import datetime
from typing import Optional, List

from pydantic import BaseModel


class PaperOut(BaseModel):
    id: uuid.UUID
    filename: str
    title: Optional[str] = None
    status: str
    error_message: Optional[str] = None
    page_count: Optional[str] = None
    uploaded_at: datetime

    class Config:
        from_attributes = True


class ExtractionOut(BaseModel):
    summary: Optional[str] = None
    problem: Optional[str] = None
    methodology: Optional[str] = None
    dataset: Optional[str] = None
    model: Optional[str] = None
    results: Optional[str] = None
    limitations: Optional[str] = None
    future_work: Optional[str] = None

    class Config:
        from_attributes = True


class PaperDetailOut(PaperOut):
    extraction: Optional[ExtractionOut] = None


class AskRequest(BaseModel):
    paper_id: uuid.UUID
    question: str


class Citation(BaseModel):
    page_num: int
    snippet: str


class AskResponse(BaseModel):
    answer: str
    citations: List[Citation]


class CompareRequest(BaseModel):
    paper_ids: List[uuid.UUID]


class ComparisonField(BaseModel):
    field: str
    values: dict  # paper_id (str) -> value string


class CompareResponse(BaseModel):
    papers: List[PaperOut]
    field_comparison: List[ComparisonField]
    narrative: str
