from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


# ── Karya Schemas ────────────────────────────────────────────
class KaryaBase(BaseModel):
    judul: str
    deskripsi: Optional[str] = None
    tahun: Optional[int] = None
    media: Optional[str] = None
    ukuran: Optional[str] = None


class KaryaCreate(KaryaBase):
    pelukis_id: int


class KaryaUpdate(BaseModel):
    judul: Optional[str] = None
    deskripsi: Optional[str] = None
    tahun: Optional[int] = None
    media: Optional[str] = None
    ukuran: Optional[str] = None


class KaryaResponse(KaryaBase):
    id: int
    pelukis_id: int
    foto_karya: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


# ── Pelukis Schemas ──────────────────────────────────────────
class PelukisBase(BaseModel):
    nama: str
    bio: Optional[str] = None
    asal: Optional[str] = None


class PelukisCreate(PelukisBase):
    pass


class PelukisUpdate(BaseModel):
    nama: Optional[str] = None
    bio: Optional[str] = None
    asal: Optional[str] = None


class PelukisResponse(PelukisBase):
    id: int
    foto_profil: Optional[str]
    created_at: datetime
    karya: List[KaryaResponse] = []

    class Config:
        from_attributes = True


class PelukisSummary(PelukisBase):
    id: int
    foto_profil: Optional[str]
    jumlah_karya: int = 0

    class Config:
        from_attributes = True
