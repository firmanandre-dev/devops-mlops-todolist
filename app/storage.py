"""
storage.py - Penyimpanan data sederhana berbasis JSON (file-based).
Pada tahap DevOps selanjutnya, ini akan diganti dengan database (PostgreSQL/SQLite).
"""

import json
import os

DATA_FILE = os.path.join(os.path.dirname(__file__), "data", "todos.json")


def _ensure_data_dir():
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)


def load_todos() -> list:
    _ensure_data_dir()
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return []


def save_todos(todos: list) -> None:
    _ensure_data_dir()
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(todos, f, ensure_ascii=False, indent=2)


def generate_id(todos: list) -> int:
    if not todos:
        return 1
    return max(t["id"] for t in todos) + 1
