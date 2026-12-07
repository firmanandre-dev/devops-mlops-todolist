# Todo List App

![CI/CD Pipeline](https://github.com/firmanandre-dev/devops-mlops-todolist/actions/workflows/ci.yml/badge.svg)

## Deskripsi
Aplikasi todolist modern untuk mencatat, mengelola, dan mengklasifikasikan tugas harian secara otomatis.  
Project ini merupakan implementasi lengkap alur pembelajaran **DevOps & MLOps** (Step 1 hingga Step 6).

## Anggota Kelompok
| No | Nama | NIM | GitHub |
|----|------|-----|--------|
| 1 | Firman Andre Setiawan | 23.01.53.0017 | [@firmanandre-dev](https://github.com/firmanandre-dev) |
| 2 | Rizal Latumasandhi Sudarto | 23.01.53.0003 | [@zaa-net](https://github.com/zaa-net) |
| 3 | Rafly Tirta Nurhuda | 23.01.53.0004 | [@raflytirtan-cell](https://github.com/raflytirtan-cell) |

---

## Tech Stack
| Layer | Teknologi |
|-------|-----------|
| Backend | Python 3.12 + Flask 3.0 + Flask-SQLAlchemy |
| Database | PostgreSQL 16 (production/Docker Compose) + SQLite fallback (lokal/CI) |
| MLOps | TF-IDF + Multinomial Naive Bayes (dual-head kategori & prioritas), model versioning, feedback loop & retrain API |
| Monitoring & Logging | Structured JSON logging, `X-Request-ID` tracing, Prometheus metrics (`/metrics`), `/health`, `/api/stats` |
| Frontend | HTML5, CSS3 (dark glassmorphism), Vanilla JS (live ML preview & filter tabs) |
| Containerisasi | Docker + Docker Compose (App, PostgreSQL, Prometheus) |
| Deployment | Gunicorn + `Procfile` + `render.yaml` + `railway.toml` |
| CI/CD | GitHub Actions (`flake8` + `pytest` + Docker build/health test + Docker Hub push) |

---

## Fitur Aplikasi
- ✅ Tambah, tandai selesai/belum selesai, dan hapus tugas (Web UI & REST API)
- ✅ Filter tugas (Semua / Aktif / Selesai) & progress bar visual
- ✅ **Auto-klasifikasi MLOps**: prediksi kategori (`Kerja`, `Belajar`, `Belanja`, `Kesehatan`, `Pribadi`) dan prioritas (`Tinggi`, `Sedang`, `Rendah`) lengkap dengan confidence score
- ✅ **Continuous Learning Loop**: koreksi label tugas disimpan sebagai feedback (`/api/ml/feedback/<id>`) untuk retraining (`/api/ml/retrain`)
- ✅ **Database PostgreSQL + SQLite fallback**: dukungan `DATABASE_URL` serta migrasi otomatis dari `app/data/todos.json` lama
- ✅ **Observability**: structured JSON logs, Prometheus `/metrics`, `/api/stats`, dan `/health`

---

## Cara Menjalankan

### A. Lokal (tanpa Docker)
```bash
# 1. Clone repositori
git clone https://github.com/firmanandre-dev/devops-mlops-todolist.git
cd devops-mlops-todolist

# 2. Buat & aktifkan virtual environment
python -m venv venv
venv\Scripts\activate      # Windows
# source venv/bin/activate  # Linux/Mac

# 3. Install dependencies
pip install -r requirements.txt

# 4. (Opsional) Latih model MLOps awal
python train.py

# 5. Jalankan aplikasi (otomatis pakai SQLite jika DATABASE_URL kosong)
python run.py
```
Akses: http://localhost:5000

### B. Menggunakan Docker Compose (Flask + PostgreSQL + Prometheus)
```bash
# Build & jalankan aplikasi + PostgreSQL
docker-compose up -d --build

# Jalankan bersama Prometheus monitoring (akses Prometheus di port 9090)
docker-compose --profile monitoring up -d --build

# Stop
docker-compose down
```
Akses aplikasi: http://localhost:5000

### C. Menggunakan Docker langsung
```bash
docker build -t devops-todolist .
docker run -p 5000:5000 devops-todolist
```

### D. Menjalankan Test & Linting
```bash
flake8 . --count --select=E9,F63,F7,F82 --show-source --statistics
flake8 . --count --max-complexity=10 --max-line-length=127 --statistics
pytest -v
```

---

## Struktur Proyek
```
devops-mlops-todolist/
├── .github/workflows/
│   └── ci.yml                 # CI/CD GitHub Actions
├── app/
│   ├── __init__.py            # App factory + DB & monitoring hooks
│   ├── config.py              # Konfigurasi env & DATABASE_URL normalization
│   ├── models.py              # Model SQLAlchemy (Todo & MLFeedback)
│   ├── storage.py             # CRUD layer & migrasi legacy todos.json
│   ├── monitoring.py          # JSON structured logging & Prometheus metrics
│   ├── routes.py              # Web UI, REST API, MLOps & monitoring endpoints
│   ├── ml/
│   │   ├── __init__.py
│   │   ├── dataset.py         # Seed dataset berlabel kategori & prioritas
│   │   ├── classifier.py      # Pipeline TF-IDF + Multinomial Naive Bayes
│   │   └── service.py         # Model registry, inferensi & retraining
│   ├── static/
│   │   ├── css/style.css      # Styling (dark glassmorphism)
│   │   └── js/app.js          # Filter tabs, live ML preview & retrain
│   └── templates/
│       └── index.html         # Main template
├── monitoring/
│   └── prometheus.yml         # Konfigurasi scrape Prometheus
├── tests/
│   ├── conftest.py
│   ├── test_app.py            # Test CRUD, API, & migrasi JSON
│   ├── test_ml.py             # Test pipeline & endpoint MLOps
│   └── test_monitoring.py     # Test /health, /metrics, & /api/stats
├── train.py                   # CLI training & evaluasi model ML
├── run.py                     # Entry point
├── requirements.txt           # Python dependencies
├── Dockerfile                 # Production container image
├── docker-compose.yml         # App + PostgreSQL + Prometheus
├── Procfile                   # Konfigurasi startup Gunicorn
├── render.yaml                # Blueprint deploy Render (Web + Postgres)
├── railway.toml               # Konfigurasi deploy Railway
├── .env.example               # Template environment variables
├── .flake8                    # Konfigurasi linter
└── README.md
```

---

## Roadmap DevOps Learning

| Step | Topik | Status |
|------|-------|--------|
| 1 | Setup project + Git + Docker | ✅ Done |
| 2 | CI/CD dengan GitHub Actions | ✅ Done |
| 3 | Migrasi ke database (PostgreSQL) | ✅ Done |
| 4 | Deployment ke cloud (Railway/Render/VPS) | ✅ Done |
| 5 | Monitoring & Logging | ✅ Done |
| 6 | MLOps integration | ✅ Done |

### Ringkasan Endpoint API & Observability
| Method | Endpoint | Fungsi |
|--------|----------|--------|
| `GET` | `/health` | Health check DB & versi model ML |
| `GET` | `/metrics` | Metrik Prometheus (`http_requests_total`, `todolist_todos_total`, `ml_predictions_total`) |
| `GET` | `/api/stats` | Statistik ringkas aplikasi & observabilitas |
| `GET` / `POST` | `/api/todos` | Daftar / tambah tugas (auto-klasifikasi ML) |
| `PATCH` | `/api/todos/<id>/toggle` | Toggle status selesai |
| `DELETE` | `/api/todos/<id>` | Hapus tugas |
| `POST` | `/api/ml/predict` | Prediksi kategori & prioritas real-time |
| `POST` | `/api/ml/feedback/<id>` | Simpan koreksi label untuk continuous learning |
| `POST` | `/api/ml/retrain` | Latih ulang model dari dataset + feedback |
| `GET` | `/api/ml/metrics` | Akurasi & metadata versi model aktif |

### Deployment Cloud (Railway / Render)
- **Render**: Hubungkan repositori ini di Render Dashboard sebagai *Blueprint*; `render.yaml` otomatis menyiapkan web service Docker dan database PostgreSQL terkelola.
- **Railway**: Hubungkan repositori dan tambahkan plugin PostgreSQL; `railway.toml` dan `Dockerfile` otomatis mem-build service serta memantau `/health`.
- **Secrets GitHub Actions**: Pastikan `DOCKER_USERNAME` dan `DOCKER_TOKEN` terisi di **GitHub → Settings → Secrets and variables → Actions** untuk push image otomatis ke Docker Hub pada branch `main`.
