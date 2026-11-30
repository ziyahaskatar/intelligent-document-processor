from fastapi import FastAPI, Depends, HTTPException, Header, UploadFile, File
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional
import models
from database import engine, SessionLocal
from pypdf import PdfReader
import io
from ai_service import analyze_document_text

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

@app.post("/documents/upload", dependencies=[Depends(verify_api_key)])
async def upload_pdf(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Sadece PDF dosyaları yüklenebilir.")

    contents = await file.read()
    pdf_reader = PdfReader(io.BytesIO(contents))

    extracted_text = ""
    for page in pdf_reader.pages:
        extracted_text += (page.extract_text() or "") + "\n"

    clean_text = extracted_text.strip()

    # Veritabanına kaydet
    new_record = models.DocumentRecord(
        filename=file.filename,
        raw_text=clean_text,
        status="Extracted"  # Metin çıkarıldı, AI analizi bekliyor
    )
    db.add(new_record)
    db.commit()
    db.refresh(new_record)

    return {
        "message": "PDF okundu ve veritabanına kaydedildi",
        "id": new_record.id,
        "filename": new_record.filename,
        "page_count": len(pdf_reader.pages),
        "status": new_record.status
    }

# 4. Kayıtlı belgeyi Gemini ile analiz etme (POST)
@app.post("/documents/{document_id}/analyze", dependencies=[Depends(verify_api_key)])
def analyze_document(document_id: int, db: Session = Depends(get_db)):
    # Veritabanında ilgili ID'ye sahip belgeyi bul
    record = db.query(models.DocumentRecord).filter(models.DocumentRecord.id == document_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Belge bulunamadı.")
    if not record.raw_text:
        raise HTTPException(status_code=400, detail="Bu belgede analiz edilecek ham metin yok.")

    # Ham metni Gemini'ye gönder
    analysis = analyze_document_text(record.raw_text)

    # Çıkan verilerle veritabanı satırını güncelle
    record.sender = analysis.sender
    record.category = analysis.category
    record.amount = analysis.amount
    record.urgency = analysis.urgency
    record.summary = analysis.summary
    record.status = "Analyzed"

    db.commit()
    db.refresh(record)

    return {"message": "Belge başarıyla analiz edildi", "data": record}