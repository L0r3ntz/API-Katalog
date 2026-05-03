from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, Form, Query
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import or_
from typing import Optional, List
import shutil, uuid, os

from database import engine, get_db, Base
import models, schemas

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="API Pameran Lukisan",
    description="API untuk mengelola data pelukis dan karya seni pada acara pameran",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

ALLOWED_TYPES = {"image/jpeg", "image/png", "image/webp"}


def save_upload(file: UploadFile, folder: str) -> str:
    """Simpan file upload dan kembalikan path-nya."""
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(status_code=400, detail="Format file harus JPG, PNG, atau WebP")
    ext = file.filename.rsplit(".", 1)[-1]
    filename = f"{uuid.uuid4().hex}.{ext}"
    path = f"uploads/{folder}/{filename}"
    with open(path, "wb") as f:
        shutil.copyfileobj(file.file, f)
    return path


# ════════════════════════════════════════════════════════════
#  PELUKIS
# ════════════════════════════════════════════════════════════

@app.get("/pelukis", response_model=List[schemas.PelukisSummary], tags=["Pelukis"])
def list_pelukis(
    q: Optional[str] = Query(None, description="Cari berdasarkan nama atau asal"),
    asal: Optional[str] = Query(None, description="Filter berdasarkan asal daerah"),
    db: Session = Depends(get_db),
):
    """Ambil semua data pelukis (dengan opsional pencarian & filter)."""
    query = db.query(models.Pelukis)
    if q:
        query = query.filter(
            or_(
                models.Pelukis.nama.ilike(f"%{q}%"),
                models.Pelukis.asal.ilike(f"%{q}%"),
            )
        )
    if asal:
        query = query.filter(models.Pelukis.asal.ilike(f"%{asal}%"))

    pelukis_list = query.all()
    result = []
    for p in pelukis_list:
        result.append(
            schemas.PelukisSummary(
                id=p.id, nama=p.nama, bio=p.bio, asal=p.asal,
                foto_profil=p.foto_profil, jumlah_karya=len(p.karya)
            )
        )
    return result


@app.post("/pelukis", response_model=schemas.PelukisResponse, status_code=201, tags=["Pelukis"])
async def create_pelukis(
    nama: str = Form(...),
    bio: Optional[str] = Form(None),
    asal: Optional[str] = Form(None),
    foto_profil: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db),
):
    """Tambah data pelukis baru."""
    foto_path = None
    if foto_profil and foto_profil.filename:
        foto_path = save_upload(foto_profil, "pelukis")

    pelukis = models.Pelukis(nama=nama, bio=bio, asal=asal, foto_profil=foto_path)
    db.add(pelukis)
    db.commit()
    db.refresh(pelukis)
    return pelukis


@app.get("/pelukis/{id}", response_model=schemas.PelukisResponse, tags=["Pelukis"])
def get_pelukis(id: int, db: Session = Depends(get_db)):
    """Ambil detail satu pelukis beserta seluruh karyanya."""
    pelukis = db.query(models.Pelukis).filter(models.Pelukis.id == id).first()
    if not pelukis:
        raise HTTPException(status_code=404, detail="Pelukis tidak ditemukan")
    return pelukis


@app.put("/pelukis/{id}", response_model=schemas.PelukisResponse, tags=["Pelukis"])
async def update_pelukis(
    id: int,
    nama: Optional[str] = Form(None),
    bio: Optional[str] = Form(None),
    asal: Optional[str] = Form(None),
    foto_profil: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db),
):
    """Update data pelukis."""
    pelukis = db.query(models.Pelukis).filter(models.Pelukis.id == id).first()
    if not pelukis:
        raise HTTPException(status_code=404, detail="Pelukis tidak ditemukan")

    if nama: pelukis.nama = nama
    if bio: pelukis.bio = bio
    if asal: pelukis.asal = asal
    if foto_profil and foto_profil.filename:
        if pelukis.foto_profil and os.path.exists(pelukis.foto_profil):
            os.remove(pelukis.foto_profil)
        pelukis.foto_profil = save_upload(foto_profil, "pelukis")

    db.commit()
    db.refresh(pelukis)
    return pelukis


@app.delete("/pelukis/{id}", tags=["Pelukis"])
def delete_pelukis(id: int, db: Session = Depends(get_db)):
    """Hapus pelukis beserta seluruh karyanya."""
    pelukis = db.query(models.Pelukis).filter(models.Pelukis.id == id).first()
    if not pelukis:
        raise HTTPException(status_code=404, detail="Pelukis tidak ditemukan")
    db.delete(pelukis)
    db.commit()
    return {"message": f"Pelukis '{pelukis.nama}' berhasil dihapus"}


# ════════════════════════════════════════════════════════════
#  KARYA
# ════════════════════════════════════════════════════════════

@app.get("/karya", response_model=List[schemas.KaryaResponse], tags=["Karya"])
def list_karya(
    q: Optional[str] = Query(None, description="Cari berdasarkan judul atau deskripsi"),
    pelukis_id: Optional[int] = Query(None, description="Filter berdasarkan ID pelukis"),
    media: Optional[str] = Query(None, description="Filter berdasarkan media (Cat Minyak, Akrilik, dll)"),
    tahun: Optional[int] = Query(None, description="Filter berdasarkan tahun"),
    db: Session = Depends(get_db),
):
    """Ambil semua karya dengan opsional filter & pencarian."""
    query = db.query(models.Karya)
    if q:
        query = query.filter(
            or_(
                models.Karya.judul.ilike(f"%{q}%"),
                models.Karya.deskripsi.ilike(f"%{q}%"),
            )
        )
    if pelukis_id:
        query = query.filter(models.Karya.pelukis_id == pelukis_id)
    if media:
        query = query.filter(models.Karya.media.ilike(f"%{media}%"))
    if tahun:
        query = query.filter(models.Karya.tahun == tahun)

    return query.all()


@app.post("/karya", response_model=schemas.KaryaResponse, status_code=201, tags=["Karya"])
async def create_karya(
    pelukis_id: int = Form(...),
    judul: str = Form(...),
    deskripsi: Optional[str] = Form(None),
    tahun: Optional[int] = Form(None),
    media: Optional[str] = Form(None),
    ukuran: Optional[str] = Form(None),
    foto_karya: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db),
):
    """Tambah karya baru milik pelukis."""
    pelukis = db.query(models.Pelukis).filter(models.Pelukis.id == pelukis_id).first()
    if not pelukis:
        raise HTTPException(status_code=404, detail="Pelukis tidak ditemukan")

    foto_path = None
    if foto_karya and foto_karya.filename:
        foto_path = save_upload(foto_karya, "karya")

    karya = models.Karya(
        pelukis_id=pelukis_id, judul=judul, deskripsi=deskripsi,
        tahun=tahun, media=media, ukuran=ukuran, foto_karya=foto_path,
    )
    db.add(karya)
    db.commit()
    db.refresh(karya)
    return karya


@app.get("/karya/{id}", response_model=schemas.KaryaResponse, tags=["Karya"])
def get_karya(id: int, db: Session = Depends(get_db)):
    """Ambil detail satu karya."""
    karya = db.query(models.Karya).filter(models.Karya.id == id).first()
    if not karya:
        raise HTTPException(status_code=404, detail="Karya tidak ditemukan")
    return karya


@app.put("/karya/{id}", response_model=schemas.KaryaResponse, tags=["Karya"])
async def update_karya(
    id: int,
    judul: Optional[str] = Form(None),
    deskripsi: Optional[str] = Form(None),
    tahun: Optional[int] = Form(None),
    media: Optional[str] = Form(None),
    ukuran: Optional[str] = Form(None),
    foto_karya: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db),
):
    """Update data karya."""
    karya = db.query(models.Karya).filter(models.Karya.id == id).first()
    if not karya:
        raise HTTPException(status_code=404, detail="Karya tidak ditemukan")

    if judul: karya.judul = judul
    if deskripsi: karya.deskripsi = deskripsi
    if tahun: karya.tahun = tahun
    if media: karya.media = media
    if ukuran: karya.ukuran = ukuran
    if foto_karya and foto_karya.filename:
        if karya.foto_karya and os.path.exists(karya.foto_karya):
            os.remove(karya.foto_karya)
        karya.foto_karya = save_upload(foto_karya, "karya")

    db.commit()
    db.refresh(karya)
    return karya


@app.delete("/karya/{id}", tags=["Karya"])
def delete_karya(id: int, db: Session = Depends(get_db)):
    """Hapus satu karya."""
    karya = db.query(models.Karya).filter(models.Karya.id == id).first()
    if not karya:
        raise HTTPException(status_code=404, detail="Karya tidak ditemukan")
    if karya.foto_karya and os.path.exists(karya.foto_karya):
        os.remove(karya.foto_karya)
    db.delete(karya)
    db.commit()
    return {"message": f"Karya '{karya.judul}' berhasil dihapus"}


# ════════════════════════════════════════════════════════════
#  SEARCH GLOBAL
# ════════════════════════════════════════════════════════════

@app.get("/search", tags=["Search"])
def search_global(
    q: str = Query(..., description="Kata kunci pencarian"),
    db: Session = Depends(get_db),
):
    """Cari pelukis dan karya sekaligus dalam satu endpoint."""
    pelukis = db.query(models.Pelukis).filter(
        or_(
            models.Pelukis.nama.ilike(f"%{q}%"),
            models.Pelukis.asal.ilike(f"%{q}%"),
        )
    ).all()

    karya = db.query(models.Karya).filter(
        or_(
            models.Karya.judul.ilike(f"%{q}%"),
            models.Karya.deskripsi.ilike(f"%{q}%"),
            models.Karya.media.ilike(f"%{q}%"),
        )
    ).all()

    return {
        "keyword": q,
        "total_pelukis": len(pelukis),
        "total_karya": len(karya),
        "pelukis": [{"id": p.id, "nama": p.nama, "asal": p.asal} for p in pelukis],
        "karya": [{"id": k.id, "judul": k.judul, "media": k.media, "pelukis_id": k.pelukis_id} for k in karya],
    }
