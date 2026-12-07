"""
monitoring.py - Structured JSON logging dan metrik Prometheus untuk observabilitas.
"""

from collections import defaultdict
from datetime import datetime, timezone
import json
import logging
import sys
import threading
import time
import uuid
from flask import Flask, g, request


class JsonLogFormatter(logging.Formatter):
    """Formatter log terstruktur berformat JSON."""

    def format(self, record: logging.LogRecord) -> str:
        payload = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        for field in ("request_id", "method", "path", "status_code", "duration_ms"):
            value = getattr(record, field, None)
            if value is not None:
                payload[field] = value
        return json.dumps(payload, ensure_ascii=False)


class MetricsRegistry:
    """Registry thread-safe untuk metrik HTTP dan MLOps berformat Prometheus."""

    def __init__(self):
        self._lock = threading.Lock()
        self.start_time = time.time()
        self.http_requests: dict[tuple[str, str, str], int] = defaultdict(int)
        self.http_duration_sum = 0.0
        self.http_duration_count = 0
        self.ml_predictions_total = 0
        self.ml_confidence_sum = 0.0
        self.ml_retrain_total = 0

    def record_http(self, method: str, path: str, status: int, duration_s: float) -> None:
        """Catat metrik request HTTP."""
        with self._lock:
            self.http_requests[(method, path, str(status))] += 1
            self.http_duration_sum += duration_s
            self.http_duration_count += 1

    def record_prediction(self, confidence: float) -> None:
        """Catat metrik inferensi ML."""
        with self._lock:
            self.ml_predictions_total += 1
            self.ml_confidence_sum += float(confidence)

    def record_retrain(self) -> None:
        """Catat jumlah retraining ML."""
        with self._lock:
            self.ml_retrain_total += 1

    def snapshot(self) -> dict:
        """Ambil ringkasan metrik untuk endpoint /api/stats."""
        with self._lock:
            total_req = sum(self.http_requests.values())
            avg_ms = (
                (self.http_duration_sum / self.http_duration_count) * 1000.0
                if self.http_duration_count > 0
                else 0.0
            )
            avg_conf = (
                self.ml_confidence_sum / self.ml_predictions_total
                if self.ml_predictions_total > 0
                else 0.0
            )
            return {
                "uptime_seconds": round(time.time() - self.start_time, 1),
                "http_requests_total": total_req,
                "http_avg_latency_ms": round(avg_ms, 2),
                "ml_predictions_total": self.ml_predictions_total,
                "ml_avg_confidence": round(avg_conf, 4),
                "ml_retrain_total": self.ml_retrain_total,
            }

    def to_prometheus_text(self, total_todos: int, done_todos: int) -> str:
        """Render seluruh metrik ke Prometheus text exposition format."""
        lines = [
            "# HELP http_requests_total Total HTTP requests processed",
            "# TYPE http_requests_total counter",
        ]
        with self._lock:
            for (method, path, status), count in sorted(self.http_requests.items()):
                lines.append(
                    f'http_requests_total{{method="{method}",path="{path}",status="{status}"}} {count}'
                )
            avg_conf = (
                self.ml_confidence_sum / self.ml_predictions_total
                if self.ml_predictions_total > 0
                else 0.0
            )
            lines.extend([
                "# HELP http_request_duration_seconds_sum Total HTTP duration in seconds",
                "# TYPE http_request_duration_seconds_sum counter",
                f"http_request_duration_seconds_sum {self.http_duration_sum:.6f}",
                "# HELP http_request_duration_seconds_count Total HTTP timed requests",
                "# TYPE http_request_duration_seconds_count counter",
                f"http_request_duration_seconds_count {self.http_duration_count}",
                "# HELP todolist_todos_total Total todos stored",
                "# TYPE todolist_todos_total gauge",
                f"todolist_todos_total {total_todos}",
                "# HELP todolist_todos_done Total completed todos",
                "# TYPE todolist_todos_done gauge",
                f"todolist_todos_done {done_todos}",
                "# HELP ml_predictions_total Total ML task predictions",
                "# TYPE ml_predictions_total counter",
                f"ml_predictions_total {self.ml_predictions_total}",
                "# HELP ml_prediction_confidence_avg Average ML prediction confidence",
                "# TYPE ml_prediction_confidence_avg gauge",
                f"ml_prediction_confidence_avg {avg_conf:.4f}",
                "# HELP ml_retrain_total Total ML model retrains triggered",
                "# TYPE ml_retrain_total counter",
                f"ml_retrain_total {self.ml_retrain_total}",
            ])
        return "\n".join(lines) + "\n"


metrics_registry = MetricsRegistry()


def configure_logging(app: Flask) -> None:
    """Konfigurasi JSON structured logging untuk Flask."""
    level_name = str(app.config.get("LOG_LEVEL", "INFO")).upper()
    level = getattr(logging, level_name, logging.INFO)

    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JsonLogFormatter())

    app.logger.handlers.clear()
    app.logger.addHandler(handler)
    app.logger.setLevel(level)
    app.logger.propagate = False


def register_monitoring_hooks(app: Flask) -> None:
    """Daftarkan hook before_request dan after_request untuk tracing & metrik."""

    @app.before_request
    def _start_timer():
        g.request_id = request.headers.get("X-Request-ID") or uuid.uuid4().hex[:12]
        g.request_start = time.perf_counter()

    @app.after_request
    def _record_request(response):
        start = getattr(g, "request_start", None)
        duration_s = (time.perf_counter() - start) if start is not None else 0.0
        duration_ms = round(duration_s * 1000.0, 2)
        request_id = getattr(g, "request_id", "-")

        response.headers["X-Request-ID"] = request_id
        if not request.path.startswith("/static"):
            metrics_registry.record_http(
                method=request.method,
                path=request.path,
                status=response.status_code,
                duration_s=duration_s,
            )
            app.logger.info(
                "HTTP request processed",
                extra={
                    "request_id": request_id,
                    "method": request.method,
                    "path": request.path,
                    "status_code": response.status_code,
                    "duration_ms": duration_ms,
                },
            )
        return response
