from fastapi import FastAPI, Depends, HTTPException, Header
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional
import models
from database import engine, SessionLocal

# Uygulama başladığında veritabanı tablolarını otomatik oluşturur
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Intelligent Document Processor API")

# Basit API anahtarı (Faz 5'te bunu .env dosyasına taşıyacağız)
API_KEY = "gizli-banka-anahtari-123"

# Veritabanı oturumu (Dependency Injection)
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Güvenlik kontrolü
def verify_api_key(x_api_key: str = Header(...)):
    if x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Geçersiz API Anahtarı")

# Gelen JSON verisinin şablonu (Pydantic)
class DocumentCreate(BaseModel):
    sender: str
    category: str
    amount: Optional[float] = None
    urgency: str = "Normal"
    summary: str

# 1. Yeni belge/talep kaydetme (POST)
@app.post("/documents", dependencies=[Depends(verify_api_key)])
def create_document(doc: DocumentCreate, db: Session = Depends(get_db)):
    new_record = models.DocumentRecord(
        sender=doc.sender,
        category=doc.category,
        amount=doc.amount,
        urgency=doc.urgency,
        summary=doc.summary
    )
    db.add(new_record)
    db.commit()
    db.refresh(new_record)
    return {"message": "Belge başarıyla kaydedildi", "data": new_record}

# 2. Tüm kayıtlı belgeleri listeleme (GET)
@app.get("/documents", dependencies=[Depends(verify_api_key)])
def get_documents(db: Session = Depends(get_db)):
    records = db.query(models.DocumentRecord).all()
    return records