"""
config.py - Konfigurasi aplikasi Flask, database PostgreSQL/SQLite, logging, dan MLOps.
"""

import os

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DEFAULT_DATA_DIR = os.path.join(BASE_DIR, "app", "data")


def normalize_database_url(database_url: str | None) -> str:
    """Normalisasi DATABASE_URL agar kompatibel dengan SQLAlchemy 2.x."""
    if not database_url:
        os.makedirs(DEFAULT_DATA_DIR, exist_ok=True)
        sqlite_path = os.path.join(DEFAULT_DATA_DIR, "todos.db")
        return f"sqlite:///{sqlite_path}"

    if database_url.startswith("postgres://"):
        return database_url.replace("postgres://", "postgresql://", 1)
    return database_url


class Config:
    """Konfigurasi standar untuk development, Docker, dan production."""

    SECRET_KEY = os.environ.get("SECRET_KEY", "devops-mlops-todolist-secret")
    SQLALCHEMY_DATABASE_URI = normalize_database_url(os.environ.get("DATABASE_URL"))
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    LOG_LEVEL = os.environ.get("LOG_LEVEL", "INFO")
    ML_ARTIFACT_DIR = os.environ.get(
        "ML_ARTIFACT_DIR",
        os.path.join(BASE_DIR, "app", "ml", "artifacts"),
    )
    LEGACY_JSON_FILE = os.path.join(DEFAULT_DATA_DIR, "todos.json")
