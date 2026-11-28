from sqlalchemy import Column, Integer, String, Float, DateTime
from datetime import datetime, timezone
from database import Base

class DocumentRecord(Base):
    __tablename__ = "document_records"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, nullable=True)     # Yüklenen PDF'in adı
    raw_text = Column(String, nullable=True)     # PDF'ten okunan ham metin
    sender = Column(String, index=True, nullable=True)
    category = Column(String, index=True, default="Uncategorized")
    amount = Column(Float, nullable=True)
    urgency = Column(String, default="Normal")
    summary = Column(String, nullable=True)
    status = Column(String, default="Pending")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))