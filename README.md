# 🎨 API Pameran Lukisan

API sederhana untuk mengelola data pelukis dan karya seni pada acara pameran.

## Tech Stack
- **Framework**: FastAPI (Python)
- **Database**: SQLite (via SQLAlchemy)
- **Upload**: File lokal di folder `uploads/`

## Instalasi & Menjalankan

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Jalankan server
uvicorn main:app --reload --port 8000
```

Server akan berjalan di: `http://localhost:8000`
Dokumentasi Swagger: `http://localhost:8000/docs`

---

## Struktur Folder

```
pameran-api/
├── main.py           # Aplikasi utama & semua endpoint
├── models.py         # Model database (SQLAlchemy)
├── schemas.py        # Skema validasi (Pydantic)
├── database.py       # Konfigurasi database
├── requirements.txt
└── uploads/
    ├── pelukis/      # Foto profil pelukis
    └── karya/        # Foto karya seni
```

---

## Endpoint

### 👤 Pelukis
| Method | Endpoint         | Deskripsi                            |
|--------|-----------------|--------------------------------------|
| GET    | /pelukis         | Ambil semua pelukis                  |
| POST   | /pelukis         | Tambah pelukis baru (form + foto)    |
| GET    | /pelukis/{id}    | Detail pelukis + semua karyanya      |
| PUT    | /pelukis/{id}    | Update data pelukis                  |
| DELETE | /pelukis/{id}    | Hapus pelukis (& semua karyanya)     |

### 🖼️ Karya
| Method | Endpoint      | Deskripsi                            |
|--------|--------------|--------------------------------------|
| GET    | /karya        | Ambil semua karya                    |
| POST   | /karya        | Tambah karya baru (form + foto)      |
| GET    | /karya/{id}   | Detail satu karya                    |
| PUT    | /karya/{id}   | Update data karya                    |
| DELETE | /karya/{id}   | Hapus karya                          |

### 🔍 Search
| Method | Endpoint        | Deskripsi                            |
|--------|----------------|--------------------------------------|
| GET    | /search?q=...   | Cari pelukis & karya sekaligus       |

---

## Query Parameter (Filter & Pencarian)

### GET /pelukis
- `?q=raden` — cari nama/asal mengandung kata "raden"
- `?asal=Aceh` — filter berdasarkan asal daerah

### GET /karya
- `?q=pantai` — cari judul/deskripsi mengandung "pantai"
- `?pelukis_id=1` — karya milik pelukis dengan ID 1
- `?media=Cat+Minyak` — filter berdasarkan media lukis
- `?tahun=2024` — filter berdasarkan tahun pembuatan

---

## Contoh Request

### Tambah Pelukis (dengan foto)
```bash
curl -X POST http://localhost:8000/pelukis \
  -F "nama=Budi Santoso" \
  -F "bio=Pelukis asal Aceh yang fokus pada tema alam" \
  -F "asal=Banda Aceh" \
  -F "foto_profil=@/path/to/foto.jpg"
```

### Tambah Karya
```bash
curl -X POST http://localhost:8000/karya \
  -F "pelukis_id=1" \
  -F "judul=Pantai Lampuuk" \
  -F "media=Cat Minyak" \
  -F "ukuran=60x80 cm" \
  -F "tahun=2024" \
  -F "foto_karya=@/path/to/lukisan.jpg"
```

### Cari Global
```bash
curl "http://localhost:8000/search?q=pantai"
```
