"""
models.py - Model database SQLAlchemy untuk Todo dan MLFeedback.
Mendukung PostgreSQL (production/Docker Compose) maupun SQLite (fallback lokal/CI).
"""

from datetime import datetime, timezone
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


class Todo(db.Model):
    """Model tabel todos."""

    __tablename__ = "todos"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    done = db.Column(db.Boolean, default=False, nullable=False)
    category = db.Column(db.String(50), default="Umum", nullable=False)
    priority = db.Column(db.String(20), default="Sedang", nullable=False)
    ml_confidence = db.Column(db.Float, default=0.0, nullable=False)
    model_version = db.Column(db.String(32), default="v1.0.0", nullable=False)
    created_at = db.Column(db.DateTime, default=_utc_now, nullable=False)
    updated_at = db.Column(db.DateTime, default=_utc_now, onupdate=_utc_now, nullable=False)

    def to_dict(self) -> dict:
        """Konversi record Todo menjadi dictionary JSON-serializable."""
        return {
            "id": self.id,
            "title": self.title,
            "done": self.done,
            "category": self.category,
            "priority": self.priority,
            "ml_confidence": round(float(self.ml_confidence), 4),
            "model_version": self.model_version,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


class MLFeedback(db.Model):
    """Model feedback pengguna untuk continuous learning (MLOps)."""

    __tablename__ = "ml_feedback"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    predicted_category = db.Column(db.String(50), nullable=False)
    actual_category = db.Column(db.String(50), nullable=False)
    predicted_priority = db.Column(db.String(20), nullable=False)
    actual_priority = db.Column(db.String(20), nullable=False)
    created_at = db.Column(db.DateTime, default=_utc_now, nullable=False)

    def to_dict(self) -> dict:
        """Konversi record MLFeedback menjadi dictionary."""
        return {
            "id": self.id,
            "title": self.title,
            "predicted_category": self.predicted_category,
            "actual_category": self.actual_category,
            "predicted_priority": self.predicted_priority,
            "actual_priority": self.actual_priority,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
