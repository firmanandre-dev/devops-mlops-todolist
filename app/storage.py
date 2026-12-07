"""
storage.py - Lapisan akses data berbasis SQLAlchemy (PostgreSQL / SQLite).
Menyediakan migrasi otomatis dari legacy todos.json jika database masih kosong.
"""

import json
import os
from typing import Optional
from .models import db, Todo, MLFeedback


def list_todos() -> list[Todo]:
    """Ambil semua tugas urut dari yang terbaru atau berdasarkan id."""
    return Todo.query.order_by(Todo.id.asc()).all()


def get_todo(todo_id: int) -> Optional[Todo]:
    """Ambil satu tugas berdasarkan id."""
    return db.session.get(Todo, todo_id)


def create_todo(
    title: str,
    category: str = "Umum",
    priority: str = "Sedang",
    ml_confidence: float = 0.0,
    model_version: str = "v1.0.0",
) -> Todo:
    """Simpan tugas baru ke database."""
    todo = Todo(
        title=title,
        done=False,
        category=category,
        priority=priority,
        ml_confidence=ml_confidence,
        model_version=model_version,
    )
    db.session.add(todo)
    db.session.commit()
    return todo


def toggle_todo_by_id(todo_id: int) -> Optional[Todo]:
    """Toggle status selesai/belum selesai pada tugas."""
    todo = get_todo(todo_id)
    if todo is None:
        return None
    todo.done = not todo.done
    db.session.commit()
    return todo


def delete_todo_by_id(todo_id: int) -> bool:
    """Hapus tugas berdasarkan id."""
    todo = get_todo(todo_id)
    if todo is None:
        return False
    db.session.delete(todo)
    db.session.commit()
    return True


def update_todo_labels(
    todo_id: int,
    category: Optional[str] = None,
    priority: Optional[str] = None,
) -> Optional[Todo]:
    """Perbarui label kategori/prioritas dan catat feedback koreksi untuk MLOps."""
    todo = get_todo(todo_id)
    if todo is None:
        return None

    predicted_category = todo.category
    predicted_priority = todo.priority

    new_category = category if category else todo.category
    new_priority = priority if priority else todo.priority

    if new_category != predicted_category or new_priority != predicted_priority:
        feedback = MLFeedback(
            title=todo.title,
            predicted_category=predicted_category,
            actual_category=new_category,
            predicted_priority=predicted_priority,
            actual_priority=new_priority,
        )
        db.session.add(feedback)

    todo.category = new_category
    todo.priority = new_priority
    db.session.commit()
    return todo


def list_feedback_samples() -> list[tuple[str, str, str]]:
    """Ambil daftar (title, actual_category, actual_priority) dari feedback pengguna."""
    rows = MLFeedback.query.order_by(MLFeedback.id.asc()).all()
    return [(row.title, row.actual_category, row.actual_priority) for row in rows]


def migrate_legacy_json_if_needed(json_path: str) -> int:
    """Impor data dari todos.json lama jika tabel todos masih kosong."""
    if not json_path or not os.path.exists(json_path):
        return 0
    if Todo.query.count() > 0:
        return 0

    try:
        with open(json_path, "r", encoding="utf-8") as f:
            items = json.load(f)
    except (OSError, json.JSONDecodeError):
        return 0

    if not isinstance(items, list):
        return 0

    imported = 0
    for item in items:
        if not isinstance(item, dict):
            continue
        title = str(item.get("title", "")).strip()
        if not title:
            continue
        todo = Todo(
            title=title[:200],
            done=bool(item.get("done", False)),
            category=str(item.get("category", "Umum"))[:50],
            priority=str(item.get("priority", "Sedang"))[:20],
        )
        db.session.add(todo)
        imported += 1

    if imported > 0:
        db.session.commit()
    return imported
