from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from database import Base
from datetime import datetime


class Pelukis(Base):
    __tablename__ = "pelukis"

    id = Column(Integer, primary_key=True, index=True)
    nama = Column(String(100), nullable=False)
    bio = Column(Text, nullable=True)
    asal = Column(String(100), nullable=True)
    foto_profil = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    karya = relationship("Karya", back_populates="pelukis", cascade="all, delete")


class Karya(Base):
    __tablename__ = "karya"

    id = Column(Integer, primary_key=True, index=True)
    pelukis_id = Column(Integer, ForeignKey("pelukis.id"), nullable=False)
    judul = Column(String(200), nullable=False)
    deskripsi = Column(Text, nullable=True)
    tahun = Column(Integer, nullable=True)
    media = Column(String(100), nullable=True)   # contoh: "Cat Minyak", "Akrilik"
    ukuran = Column(String(50), nullable=True)   # contoh: "60x80 cm"
    foto_karya = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    pelukis = relationship("Pelukis", back_populates="karya")
