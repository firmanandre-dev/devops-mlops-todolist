"""
test_ml.py - Pengujian MLOps pipeline: training, persistensi artifact, inferensi, feedback, retrain.
"""

from app.ml.classifier import TaskClassifierModel
from app.ml.dataset import CATEGORIES, PRIORITIES, SEED_DATASET


def test_classifier_train_save_load(tmp_path):
    model = TaskClassifierModel()
    metrics = model.train(SEED_DATASET, version="v1.0.0")

    assert metrics["version"] == "v1.0.0"
    assert metrics["total_samples"] == len(SEED_DATASET)
    assert metrics["category_accuracy"] >= 0.6
    assert metrics["priority_accuracy"] >= 0.5

    artifact = tmp_path / "model.json"
    model.save(str(artifact))
    loaded = TaskClassifierModel.load(str(artifact))

    pred = loaded.predict("Kerjakan tugas kuliah DevOps sebelum deadline")
    assert pred["category"] in CATEGORIES
    assert pred["priority"] in PRIORITIES
    assert 0.0 < pred["confidence"] <= 1.0


def test_ml_endpoints_predict_feedback_retrain(client):
    # Prediksi real-time
    resp = client.post("/api/ml/predict", json={"title": "Jogging pagi di taman"})
    assert resp.status_code == 200
    pred = resp.get_json()
    assert pred["category"] == "Kesehatan"
    assert "latency_ms" in pred

    # Validasi input kosong
    assert client.post("/api/ml/predict", json={"title": ""}).status_code == 400

    # Buat todo lalu kirim feedback koreksi label
    todo = client.post("/api/todos", json={"title": "Review modul pembelajaran"}).get_json()
    resp = client.post(
        f"/api/ml/feedback/{todo['id']}",
        json={"category": "Belajar", "priority": "Tinggi"},
    )
    assert resp.status_code == 200
    assert resp.get_json()["feedback_recorded"] is True

    # Retrain menggunakan feedback
    retrain_resp = client.post("/api/ml/retrain")
    assert retrain_resp.status_code == 200
    retrain_data = retrain_resp.get_json()
    assert retrain_data["status"] == "retrained"
    assert retrain_data["metrics"]["version"] == "v1.0.1"
    assert retrain_data["metrics"]["feedback_samples"] >= 1

    # Cek metrics endpoint
    metrics_resp = client.get("/api/ml/metrics")
    assert metrics_resp.status_code == 200
    assert metrics_resp.get_json()["version"] == "v1.0.1"
