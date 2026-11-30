import os
from typing import Optional
from pydantic import BaseModel
from google import genai
from dotenv import load_dotenv

# .env dosyasındaki GEMINI_API_KEY değişkenini yükler
load_dotenv()

# Gemini istemcisini başlatır
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# Gemini'nin bize DÖNDÜRMEK ZORUNDA OLDUĞU katı JSON şablonu
class DocumentAnalysis(BaseModel):
    sender: str
    category: str             # Örn: Fatura, Müşteri Talebi, Sözleşme
    amount: Optional[float]   # Belgede parasal tutar yoksa null döner
    urgency: str              # Düşük, Normal, Yüksek
    summary: str              # Maksimum 2 cümlelik Türkçe özet

def analyze_document_text(raw_text: str) -> DocumentAnalysis:
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=(
            "Sen kurumsal bir belge analiz asistanısın. Aşağıdaki ham belge metnini incele "
            "ve istenen alanları eksiksiz, doğru bir şekilde çıkar. "
            "Eğer belgede parasal bir tutar yoksa amount alanını null bırak. "
            "Özet (summary) alanı maksimum 2 cümle ve Türkçe olsun.\n\n"
            f"Belge Metni:\n{raw_text}"
        ),
        config={
            "response_mime_type": "application/json",
            "response_schema": DocumentAnalysis,
        },
    )
    return response.parsed