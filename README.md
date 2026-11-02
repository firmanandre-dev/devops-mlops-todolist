# Todo List App

![CI/CD Pipeline](https://github.com/firmanandre-dev/devops-mlops-todolist/actions/workflows/ci.yml/badge.svg)

## Deskripsi
Aplikasi todolist sederhana untuk mencatat, mengelola, dan menandai tugas harian.  
Project ini juga menjadi workspace pembelajaran **DevOps & MLOps** sepanjang semester.

## Anggota Kelompok
| No | Nama | NIM | GitHub |
|----|------|-----|--------|
| 1 | Firman Andre Setiawan | 23.01.53.0017 | [@firmanandre-dev](https://github.com/firmanandre-dev) |
| 2 | Rizal Latumasandhi Sudarto | 23.01.53.0003 | [@zaa-net](https://github.com/zaa-net) |
| 3 | Rafly Tirta Nurhuda | 23.01.53.0004 | [@raflytirtan-cell](https://github.com/raflytirtan-cell) |

---

## Tujuan Project
Membuat aplikasi todolist sederhana sebagai bahan latihan alur DevOps:
- Version control (Git & GitHub)
- CI/CD pipeline
- Containerisasi (Docker)
- Deployment ke cloud

---

## Tech Stack
| Layer | Teknologi |
|-------|-----------|
| Backend | Python 3.12 + Flask 3.0 |
| Frontend | HTML5, CSS3, Vanilla JS |
| Containerisasi | Docker + Docker Compose |
| Storage (saat ini) | JSON file-based |
| Web Server (production) | Gunicorn |

---

## Fitur Aplikasi
- ✅ Tambah tugas baru
- ✅ Tandai tugas selesai / belum selesai
- ✅ Hapus tugas
- ✅ Filter tugas (Semua / Aktif / Selesai)
- ✅ Progress bar visual
- ✅ Health check endpoint (`/health`)

---

## Cara Menjalankan

### A. Lokal (tanpa Docker)
```bash
# 1. Clone repositori
git clone https://github.com/firmanandre-dev/devops-mlops-todolist.git
cd devops-mlops-todolist

# 2. Buat virtual environment
python -m venv venv
venv\Scripts\activate      # Windows
# source venv/bin/activate  # Linux/Mac

# 3. Install dependencies
pip install -r requirements.txt

# 4. Jalankan aplikasi
python run.py
```
Akses: http://localhost:5000

### B. Menggunakan Docker Compose (Direkomendasikan)
```bash
# Build & jalankan
docker-compose up --build

# Jalankan di background
docker-compose up -d --build

# Stop
docker-compose down
```
Akses: http://localhost:5000

### C. Menggunakan Docker langsung
```bash
# Build image
docker build -t devops-todolist .

# Jalankan container
docker run -p 5000:5000 devops-todolist
```

---

## Struktur Proyek
```
devops-mlops-todolist/
├── app/
│   ├── __init__.py        # App factory (Flask)
│   ├── routes.py          # Route handlers + health check
│   ├── storage.py         # JSON-based data storage
│   ├── data/              # Penyimpanan data (tidak di-commit)
│   ├── static/
│   │   ├── css/style.css  # Styling (dark glassmorphism)
│   │   └── js/app.js      # Client-side logic
│   └── templates/
│       └── index.html     # Main template
├── run.py                 # Entry point
├── requirements.txt       # Python dependencies
├── Dockerfile             # Container definition
├── docker-compose.yml     # Multi-service orchestration
├── .gitignore
├── .dockerignore
└── README.md
```

---

## Roadmap DevOps Learning

| Step | Topik | Status |
|------|-------|--------|
| 1 | Setup project + Git + Docker | ✅ Done |
| 2 | CI/CD dengan GitHub Actions | ✅ Done |
| 3 | Migrasi ke database (PostgreSQL) | 🔜 Next |
| 4 | Deployment ke cloud (Railway/Render/VPS) | 📋 Planned |
| 5 | Monitoring & Logging | 📋 Planned |
| 6 | MLOps integration | 📋 Planned |

### Step 2 — Detail CI/CD Pipeline

Workflow GitHub Actions tersedia di `.github/workflows/ci.yml` dengan 3 jobs:

| Job | Deskripsi | Trigger |
|-----|-----------|--------|
| 🧪 Lint & Test | Flake8 linting + import check | Semua push & PR |
| 🐳 Build Docker | Build image + health check test | Setelah test pass |
| 🚀 Push ke Docker Hub | Push image ke registry | Push ke `main` saja |

#### Setup Secrets (untuk Docker Hub push)
Tambahkan secrets berikut di **GitHub → Settings → Secrets and variables → Actions**:
```
DOCKER_USERNAME  = username Docker Hub kamu
DOCKER_TOKEN     = access token Docker Hub (bukan password)
```

---

## Health Check
Endpoint tersedia untuk monitoring container:
```
GET /health
→ {"status": "ok", "service": "devops-mlops-todolist"}
```
