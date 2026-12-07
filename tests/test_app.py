"""
test_app.py - Unit & integration tests untuk CRUD Todo, REST API, dan migrasi DB.
"""

import json

from app import create_app
from app.config import normalize_database_url
import app.ml.service as ml_service


def test_normalize_database_url_postgres_scheme():
    url = normalize_database_url("postgres://user:pass@host:5432/db")
    assert url == "postgresql://user:pass@host:5432/db"


def test_index_renders_empty_state(client):
    resp = client.get("/")
    assert resp.status_code == 200
    assert b"Belum ada tugas" in resp.data


def test_html_crud_flow(client):
    # Tambah tugas
    resp = client.post("/add", data={"title": "Deploy aplikasi Flask ke server"}, follow_redirects=True)
    assert resp.status_code == 200
    assert b"Deploy aplikasi Flask ke server" in resp.data

    # Ambil id lewat API
    todos = client.get("/api/todos").get_json()["todos"]
    assert len(todos) == 1
    todo_id = todos[0]["id"]
    assert todos[0]["done"] is False

    # Toggle status
    resp = client.post(f"/toggle/{todo_id}", follow_redirects=True)
    assert resp.status_code == 200
    todos = client.get("/api/todos").get_json()["todos"]
    assert todos[0]["done"] is True

    # Hapus tugas
    resp = client.post(f"/delete/{todo_id}", follow_redirects=True)
    assert resp.status_code == 200
    assert client.get("/api/todos").get_json()["count"] == 0


def test_api_todos_crud_and_validation(client):
    # Empty title ditolak
    resp = client.post("/api/todos", json={"title": "   "})
    assert resp.status_code == 400

    # Create
    resp = client.post("/api/todos", json={"title": "Beli beras dan telur"})
    assert resp.status_code == 201
    created = resp.get_json()
    assert created["category"] == "Belanja"
    todo_id = created["id"]

    # Toggle
    resp = client.patch(f"/api/todos/{todo_id}/toggle")
    assert resp.status_code == 200
    assert resp.get_json()["done"] is True

    # Delete
    resp = client.delete(f"/api/todos/{todo_id}")
    assert resp.status_code == 200
    assert resp.get_json()["deleted"] is True

    # Toggle / delete id tidak ada -> 404
    assert client.patch("/api/todos/9999/toggle").status_code == 404
    assert client.delete("/api/todos/9999").status_code == 404


def test_legacy_json_auto_migration(tmp_path):
    ml_service._cached_model = None
    ml_service._cached_path = None
    legacy_file = tmp_path / "todos.json"
    legacy_file.write_text(
        json.dumps([{"id": 1, "title": "Tugas lama dari JSON", "done": True}]),
        encoding="utf-8",
    )

    app = create_app(
        test_config={
            "TESTING": True,
            "SQLALCHEMY_DATABASE_URI": f"sqlite:///{tmp_path / 'migrated.db'}",
            "ML_ARTIFACT_DIR": str(tmp_path / "artifacts"),
            "LEGACY_JSON_FILE": str(legacy_file),
        }
    )
    client = app.test_client()
    todos = client.get("/api/todos").get_json()["todos"]
    assert len(todos) == 1
    assert todos[0]["title"] == "Tugas lama dari JSON"
    assert todos[0]["done"] is True
