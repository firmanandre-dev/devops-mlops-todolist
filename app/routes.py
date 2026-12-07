"""
routes.py - Route handlers UI, REST API, MLOps endpoints, Health check, dan Metrics.
"""

from flask import (
    Blueprint,
    Response,
    current_app,
    jsonify,
    redirect,
    render_template,
    request,
    url_for,
)
from sqlalchemy import text

from .ml.dataset import CATEGORIES, PRIORITIES
from .ml.service import get_model_metrics, predict_task, retrain_model
from .models import MLFeedback, Todo, db
from .monitoring import metrics_registry
from .storage import (
    create_todo,
    delete_todo_by_id,
    list_feedback_samples,
    list_todos,
    toggle_todo_by_id,
    update_todo_labels,
)

main = Blueprint("main", __name__)


def _artifact_dir() -> str:
    return current_app.config.get("ML_ARTIFACT_DIR", "")


def _classify_if_needed(title: str, category: str, priority: str) -> dict:
    """Gunakan model ML untuk memprediksi kategori/prioritas jika tidak diisi manual."""
    prediction = predict_task(title, artifact_dir=_artifact_dir())
    metrics_registry.record_prediction(prediction["confidence"])
    return {
        "category": category if category in CATEGORIES else prediction["category"],
        "priority": priority if priority in PRIORITIES else prediction["priority"],
        "ml_confidence": prediction["confidence"],
        "model_version": prediction["model_version"],
    }


@main.route("/")
def index():
    """Halaman utama TodoList dengan metrik MLOps & observability ringkas."""
    todos = list_todos()
    ml_metrics = get_model_metrics(artifact_dir=_artifact_dir())
    stats = metrics_registry.snapshot()
    return render_template(
        "index.html",
        todos=todos,
        categories=CATEGORIES,
        priorities=PRIORITIES,
        ml_metrics=ml_metrics,
        stats=stats,
    )


@main.route("/add", methods=["POST"])
def add_todo():
    """Tambah tugas baru via form HTML dengan auto-klasifikasi MLOps."""
    title = request.form.get("title", "").strip()
    if title:
        chosen_cat = request.form.get("category", "").strip()
        chosen_pri = request.form.get("priority", "").strip()
        ml_info = _classify_if_needed(title, chosen_cat, chosen_pri)
        create_todo(title=title, **ml_info)
    return redirect(url_for("main.index"))


@main.route("/toggle/<int:todo_id>", methods=["POST"])
def toggle_todo(todo_id: int):
    """Toggle status selesai/belum selesai via form HTML."""
    toggle_todo_by_id(todo_id)
    return redirect(url_for("main.index"))


@main.route("/delete/<int:todo_id>", methods=["POST"])
def delete_todo(todo_id: int):
    """Hapus tugas via form HTML."""
    delete_todo_by_id(todo_id)
    return redirect(url_for("main.index"))


# --- REST API Endpoints ---
@main.route("/api/todos", methods=["GET"])
def api_list_todos():
    """Ambil daftar seluruh tugas dalam format JSON."""
    todos = [t.to_dict() for t in list_todos()]
    return jsonify({"todos": todos, "count": len(todos)}), 200


@main.route("/api/todos", methods=["POST"])
def api_create_todo():
    """Buat tugas baru melalui JSON API dengan klasifikasi ML otomatis."""
    data = request.get_json(silent=True) or {}
    title = str(data.get("title", "")).strip()
    if not title:
        return jsonify({"error": "title is required"}), 400

    chosen_cat = str(data.get("category", "")).strip()
    chosen_pri = str(data.get("priority", "")).strip()
    ml_info = _classify_if_needed(title, chosen_cat, chosen_pri)
    todo = create_todo(title=title[:200], **ml_info)
    return jsonify(todo.to_dict()), 201


@main.route("/api/todos/<int:todo_id>/toggle", methods=["PATCH", "POST"])
def api_toggle_todo(todo_id: int):
    """Toggle status tugas via JSON API."""
    todo = toggle_todo_by_id(todo_id)
    if todo is None:
        return jsonify({"error": "todo not found"}), 404
    return jsonify(todo.to_dict()), 200


@main.route("/api/todos/<int:todo_id>", methods=["DELETE"])
def api_delete_todo(todo_id: int):
    """Hapus tugas via JSON API."""
    deleted = delete_todo_by_id(todo_id)
    if not deleted:
        return jsonify({"error": "todo not found"}), 404
    return jsonify({"deleted": True, "id": todo_id}), 200


# --- MLOps Endpoints ---
@main.route("/api/ml/predict", methods=["POST"])
def api_ml_predict():
    """Prediksi kategori & prioritas tugas secara real-time sebelum disimpan."""
    data = request.get_json(silent=True) or {}
    title = str(data.get("title", "")).strip()
    if not title:
        return jsonify({"error": "title is required"}), 400

    prediction = predict_task(title, artifact_dir=_artifact_dir())
    metrics_registry.record_prediction(prediction["confidence"])
    return jsonify(prediction), 200


@main.route("/api/ml/feedback/<int:todo_id>", methods=["POST"])
def api_ml_feedback(todo_id: int):
    """Koreksi label tugas sekaligus simpan feedback untuk retraining model."""
    data = request.get_json(silent=True) or {}
    category = str(data.get("category", "")).strip() or None
    priority = str(data.get("priority", "")).strip() or None

    if category and category not in CATEGORIES:
        return jsonify({"error": "invalid category"}), 400
    if priority and priority not in PRIORITIES:
        return jsonify({"error": "invalid priority"}), 400

    todo = update_todo_labels(todo_id, category=category, priority=priority)
    if todo is None:
        return jsonify({"error": "todo not found"}), 404
    return jsonify({"todo": todo.to_dict(), "feedback_recorded": True}), 200


@main.route("/api/ml/retrain", methods=["POST"])
def api_ml_retrain():
    """Latih ulang model MLOps menggunakan dataset + feedback pengguna."""
    feedback_samples = list_feedback_samples()
    metrics = retrain_model(
        feedback_samples=feedback_samples,
        artifact_dir=_artifact_dir(),
    )
    metrics_registry.record_retrain()
    return jsonify({"status": "retrained", "metrics": metrics}), 200


@main.route("/api/ml/metrics", methods=["GET"])
def api_ml_metrics():
    """Lihat metrik model MLOps aktif dan jumlah feedback tersimpan."""
    metrics = get_model_metrics(artifact_dir=_artifact_dir())
    metrics["stored_feedback_count"] = MLFeedback.query.count()
    return jsonify(metrics), 200


# --- Health Check & Monitoring Endpoints ---
@main.route("/health")
def health():
    """Endpoint health check untuk Docker, CI/CD, Railway/Render, dan monitoring."""
    try:
        db.session.execute(text("SELECT 1"))
        db_status = "connected"
    except Exception:
        return jsonify({
            "status": "error",
            "service": "devops-mlops-todolist",
            "database": "disconnected",
        }), 503

    ml_metrics = get_model_metrics(artifact_dir=_artifact_dir())
    return jsonify({
        "status": "ok",
        "service": "devops-mlops-todolist",
        "database": db_status,
        "ml_model_version": ml_metrics.get("version", "v1.0.0"),
    }), 200


@main.route("/metrics")
def prometheus_metrics():
    """Endpoint Prometheus metrics exposition."""
    total_todos = Todo.query.count()
    done_todos = Todo.query.filter_by(done=True).count()
    payload = metrics_registry.to_prometheus_text(total_todos, done_todos)
    return Response(payload, mimetype="text/plain; version=0.0.4; charset=utf-8")


@main.route("/api/stats")
def api_stats():
    """Ringkasan observabilitas aplikasi dan statistik tugas."""
    total_todos = Todo.query.count()
    done_todos = Todo.query.filter_by(done=True).count()
    snapshot = metrics_registry.snapshot()
    snapshot.update({
        "todos_total": total_todos,
        "todos_done": done_todos,
        "todos_active": total_todos - done_todos,
        "feedback_samples": MLFeedback.query.count(),
        "ml_model": get_model_metrics(artifact_dir=_artifact_dir()),
    })
    return jsonify(snapshot), 200
