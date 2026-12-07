# ============================================================
# Dockerfile — DevOps MLOps TodoList
# Production-ready image (Python 3.12 + Gunicorn + ML artifact)
# ============================================================

FROM python:3.12-slim

LABEL maintainer="firmanandre-dev"
LABEL description="DevOps MLOps TodoList — Flask + PostgreSQL + MLOps + Monitoring"
LABEL version="2.0.0"

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    FLASK_ENV=production \
    FLASK_APP=run.py \
    PORT=5000

WORKDIR /app

# Install dependencies terlebih dahulu (layer caching optimal)
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt gunicorn==22.0.0

# Copy source code
COPY . .

# Siapkan direktori writable dan pre-train model ML awal
RUN mkdir -p /app/app/data /app/app/ml/artifacts && \
    python train.py && \
    addgroup --system appgroup && \
    adduser --system --ingroup appgroup appuser && \
    chown -R appuser:appgroup /app

USER appuser

EXPOSE 5000

HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
  CMD python -c "import os, urllib.request; port = os.environ.get('PORT', '5000'); urllib.request.urlopen(f'http://localhost:{port}/health')" || exit 1

CMD ["sh", "-c", "gunicorn --bind 0.0.0.0:${PORT:-5000} --workers 2 --timeout 60 run:app"]
