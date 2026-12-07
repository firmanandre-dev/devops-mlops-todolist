"""
service.py - Model registry & inference service untuk MLOps pipeline.
Mengelola pemuatan artifact, inferensi dengan pengukuran latensi, dan retraining.
"""

import os
import threading
import time
from typing import Optional

from .classifier import TaskClassifierModel
from .dataset import SEED_DATASET

_lock = threading.Lock()
_cached_model: Optional[TaskClassifierModel] = None
_cached_path: Optional[str] = None


def _default_artifact_path(artifact_dir: Optional[str] = None) -> str:
    base_dir = artifact_dir or os.path.join(os.path.dirname(__file__), "artifacts")
    return os.path.join(base_dir, "task_classifier.json")


def _next_version(current_version: str) -> str:
    """Naikkan patch version (mis. v1.0.0 -> v1.0.1)."""
    clean = current_version.lstrip("v")
    parts = clean.split(".")
    if len(parts) == 3 and all(p.isdigit() for p in parts):
        major, minor, patch = int(parts[0]), int(parts[1]), int(parts[2])
        return f"v{major}.{minor}.{patch + 1}"
    return "v1.0.1"


def get_or_create_model(artifact_dir: Optional[str] = None) -> TaskClassifierModel:
    """Muat model dari artifact atau latih model awal jika belum ada."""
    global _cached_model, _cached_path
    artifact_path = _default_artifact_path(artifact_dir)

    with _lock:
        if _cached_model is not None and _cached_path == artifact_path:
            return _cached_model

        if os.path.exists(artifact_path):
            _cached_model = TaskClassifierModel.load(artifact_path)
            _cached_path = artifact_path
            return _cached_model

        model = TaskClassifierModel()
        model.train(SEED_DATASET, version="v1.0.0")
        model.save(artifact_path)
        _cached_model = model
        _cached_path = artifact_path
        return _cached_model


def predict_task(title: str, artifact_dir: Optional[str] = None) -> dict:
    """Prediksi kategori dan prioritas tugas beserta latensi inferensi."""
    start = time.perf_counter()
    model = get_or_create_model(artifact_dir)
    result = model.predict(title)
    latency_ms = round((time.perf_counter() - start) * 1000.0, 3)
    result["latency_ms"] = latency_ms
    return result


def retrain_model(
    feedback_samples: Optional[list[tuple[str, str, str]]] = None,
    artifact_dir: Optional[str] = None,
) -> dict:
    """Latih ulang model menggunakan seed dataset ditambah feedback pengguna."""
    global _cached_model, _cached_path
    artifact_path = _default_artifact_path(artifact_dir)

    with _lock:
        current_version = "v1.0.0"
        if os.path.exists(artifact_path):
            existing = TaskClassifierModel.load(artifact_path)
            current_version = existing.version

        new_version = _next_version(current_version)
        combined = list(SEED_DATASET)
        if feedback_samples:
            combined.extend(feedback_samples)

        model = TaskClassifierModel()
        metrics = model.train(combined, version=new_version)
        metrics["feedback_samples"] = len(feedback_samples or [])
        model.metrics = metrics
        model.save(artifact_path)

        _cached_model = model
        _cached_path = artifact_path
        return metrics


def get_model_metrics(artifact_dir: Optional[str] = None) -> dict:
    """Ambil metadata dan metrik evaluasi model aktif."""
    model = get_or_create_model(artifact_dir)
    return dict(model.metrics)
