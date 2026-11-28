from sqlalchemy import Column, Integer, String, Float, DateTime
from datetime import datetime, timezone
from database import Base

class DocumentRecord(Base):
    __tablename__ = "document_records"

    id = Column(Integer, primary_key=True, index=True)
    sender = Column(String, index=True)          # Gönderen kişi/kurum (örn: mail adresi)
    category = Column(String, index=True)        # Fatura, Sözleşme, Müşteri Talebi vb.
    amount = Column(Float, nullable=True)        # Belgedeki tutar (her belgede tutar olmayabilir, o yüzden nullable=True)
    urgency = Column(String, default="Normal")   # Düşük, Normal, Yüksek
    summary = Column(String)                     # Belgenin/talebin kısa özeti
    status = Column(String, default="Pending")   # Pending, Approved, Needs_Review
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))