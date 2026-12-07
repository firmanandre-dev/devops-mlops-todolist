"""
conftest.py - Fixtures pytest untuk isolasi database dan model artifact tiap test.
"""

import pytest

from app import create_app
import app.ml.service as ml_service


@pytest.fixture()
def app(tmp_path):
    """Buat instance Flask terisolasi dengan SQLite & artifact sementara."""
    ml_service._cached_model = None
    ml_service._cached_path = None

    db_file = tmp_path / "test_todos.db"
    artifact_dir = tmp_path / "ml_artifacts"
    legacy_json = tmp_path / "todos.json"

    application = create_app(
        test_config={
            "TESTING": True,
            "SQLALCHEMY_DATABASE_URI": f"sqlite:///{db_file}",
            "ML_ARTIFACT_DIR": str(artifact_dir),
            "LEGACY_JSON_FILE": str(legacy_json),
        }
    )
    yield application

    ml_service._cached_model = None
    ml_service._cached_path = None


@pytest.fixture()
def client(app):
    """Flask test client."""
    return app.test_client()
