import uuid
from datetime import datetime

from sqlalchemy import Column, String, DateTime, Text
from sqlalchemy.dialects.postgresql import UUID

from app.db import Base


class Paper(Base):
    __tablename__ = "papers"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    filename = Column(String, nullable=False)
    title = Column(String, nullable=True)  # best-guess title, filled after extraction
    status = Column(String, nullable=False, default="processing")  # processing | ready | failed
    error_message = Column(Text, nullable=True)
    page_count = Column(String, nullable=True)
    uploaded_at = Column(DateTime, default=datetime.utcnow)
