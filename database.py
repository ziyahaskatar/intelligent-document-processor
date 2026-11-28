from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# SQLite veritabanı dosyamızın yolu (proje klasöründe otomatik oluşacak)
SQLALCHEMY_DATABASE_URL = "sqlite:///./documents.db"

# Veritabanı motorunu başlatıyoruz
# check_same_thread=False: FastAPI birden fazla isteği aynı anda işlediği için SQLite'da bu ayar şarttır
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)

# Her API isteğinde veritabanıyla konuşacak oturum (session) üreticisi
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Tablo modellerimizin miras alacağı temel sınıf
Base = declarative_base()