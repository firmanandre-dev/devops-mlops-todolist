"""
test_monitoring.py - Pengujian endpoint /health, /metrics (Prometheus), /api/stats, dan X-Request-ID.
"""


def test_health_endpoint(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["status"] == "ok"
    assert data["service"] == "devops-mlops-todolist"
    assert data["database"] == "connected"
    assert "ml_model_version" in data
    assert "X-Request-ID" in resp.headers


def test_prometheus_metrics_endpoint(client):
    client.post("/api/todos", json={"title": "Minum air putih"})
    resp = client.get("/metrics")
    assert resp.status_code == 200
    text = resp.data.decode("utf-8")
    assert "http_requests_total" in text
    assert "todolist_todos_total 1" in text
    assert "ml_predictions_total" in text


def test_stats_endpoint(client):
    client.post("/api/todos", json={"title": "Bayar tagihan listrik"})
    resp = client.get("/api/stats")
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["todos_total"] == 1
    assert data["todos_active"] == 1
    assert "uptime_seconds" in data
    assert "ml_model" in data
