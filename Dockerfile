# ============================================================
# Dockerfile — DevOps MLOps TodoList
# Stage: Development (single-stage untuk step awal)
# Tahap selanjutnya: multi-stage build untuk production
# ============================================================

FROM python:3.12-slim

# Metadata
LABEL maintainer="firmanandre-dev"
LABEL description="DevOps MLOps TodoList — Aplikasi pembelajaran"
LABEL version="1.0.0"

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    FLASK_ENV=production \
    FLASK_APP=run.py

# Set working directory
WORKDIR /app

# Install dependencies terlebih dahulu (layer caching optimal)
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copy source code
COPY . .

# Buat direktori data agar persist saat tidak pakai volume
RUN mkdir -p /app/app/data

# Expose port
EXPOSE 5000

# Health check (penting untuk container orchestration)
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:5000/health')" || exit 1

# Gunakan gunicorn untuk production (bukan Flask dev server)
RUN pip install --no-cache-dir gunicorn==22.0.0

CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "--timeout", "60", "run:app"]
