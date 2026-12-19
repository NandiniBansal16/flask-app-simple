"""Production-ready Flask application designed for container and ECS deployments."""

import json
import logging
import os
import platform
import socket
import threading
import time
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, Optional, Tuple

from flask import Flask, Response, g, jsonify, request
from werkzeug.exceptions import HTTPException

from api.v1 import api_v1_bp


def _parse_bool(value: Optional[str], default: bool = False) -> bool:
    """Parse common truthy strings into a boolean."""
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _sanitize_request_id(value: Optional[str]) -> str:
    """Accept a safe incoming X-Request-ID header or generate a new UUID."""
    if not value:
        return str(uuid.uuid4())
    cleaned = value.strip().replace("\r", "").replace("\n", "")
    if not cleaned:
        return str(uuid.uuid4())
    return cleaned[:64]


class JsonLogFormatter(logging.Formatter):
    """Formats log records as single-line JSON for CloudWatch/ECS ingestion."""

    def format(self, record: logging.LogRecord) -> str:
        payload: Dict[str, Any] = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        for field in (
            "request_id",
            "method",
            "path",
            "status_code",
            "duration_ms",
            "remote_addr",
        ):
            if hasattr(record, field):
                payload[field] = getattr(record, field)
        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)
        return json.dumps(payload)


def _configure_logging(app: Flask) -> None:
    """Attach a structured JSON stdout handler once per application logger."""
    log_level_name = str(app.config["LOG_LEVEL"]).upper()
    log_level = getattr(logging, log_level_name, logging.INFO)

    app.logger.setLevel(log_level)
    app.logger.propagate = False

    if not any(getattr(h, "_json_structured", False) for h in app.logger.handlers):
        app.logger.handlers.clear()
        handler = logging.StreamHandler()
        handler.setFormatter(JsonLogFormatter())
        handler._json_structured = True  # type: ignore[attr-defined]
        app.logger.addHandler(handler)


class RequestMetrics:
    """Thread-safe in-memory request counters for lightweight observability."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self.total_requests = 0
        self.status_counts: Dict[str, int] = {}

    def record(self, status_code: int) -> None:
        status_class = f"{status_code // 100}xx"
        with self._lock:
            self.total_requests += 1
            self.status_counts[status_class] = self.status_counts.get(status_class, 0) + 1

    def snapshot(self) -> Tuple[int, Dict[str, int]]:
        with self._lock:
            return self.total_requests, dict(self.status_counts)


def create_app(config_overrides: Optional[Dict[str, Any]] = None) -> Flask:
    """Application factory creating a configured Flask instance."""
    flask_app = Flask(__name__)

    flask_app.config.from_mapping(
        APP_NAME=os.getenv("APP_NAME", "flask-app-simple"),
        APP_ENV=os.getenv("APP_ENV", "development"),
        APP_VERSION=os.getenv("APP_VERSION", "1.0.0"),
        DEBUG=_parse_bool(os.getenv("DEBUG"), default=False),
        LOG_LEVEL=os.getenv("LOG_LEVEL", "INFO"),
    )

    if config_overrides:
        flask_app.config.update(config_overrides)

    _configure_logging(flask_app)

    start_monotonic = time.monotonic()
    metrics = RequestMetrics()
    flask_app.config["START_TIME_MONOTONIC"] = start_monotonic
    flask_app.extensions["metrics"] = metrics

    def _uptime_seconds() -> float:
        return round(time.monotonic() - start_monotonic, 3)

    @flask_app.before_request
    def before_request() -> None:
        g.request_id = _sanitize_request_id(request.headers.get("X-Request-ID"))
        g.start_time = time.perf_counter()

    @flask_app.after_request
    def after_request(response: Response) -> Response:
        duration_ms = round((time.perf_counter() - g.get("start_time", time.perf_counter())) * 1000, 2)
        request_id = g.get("request_id", str(uuid.uuid4()))

        response.headers["X-Request-ID"] = request_id
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"

        metrics.record(response.status_code)

        if request.path != "/health":
            flask_app.logger.info(
                "request completed",
                extra={
                    "request_id": request_id,
                    "method": request.method,
                    "path": request.path,
                    "status_code": response.status_code,
                    "duration_ms": duration_ms,
                    "remote_addr": request.headers.get("X-Forwarded-For", request.remote_addr),
                },
            )
        return response

    @flask_app.errorhandler(HTTPException)
    def handle_http_exception(exc: HTTPException) -> Tuple[Response, int]:
        return (
            jsonify(
                {
                    "error": exc.name,
                    "message": exc.description,
                    "status_code": exc.code,
                    "request_id": g.get("request_id"),
                }
            ),
            exc.code or 500,
        )

    @flask_app.errorhandler(Exception)
    def handle_unexpected_exception(exc: Exception) -> Tuple[Response, int]:
        flask_app.logger.exception(
            "unhandled exception",
            extra={
                "request_id": g.get("request_id"),
                "method": request.method,
                "path": request.path,
            },
        )
        return (
            jsonify(
                {
                    "error": "Internal Server Error",
                    "message": "An unexpected error occurred.",
                    "status_code": 500,
                    "request_id": g.get("request_id"),
                }
            ),
            500,
        )

    @flask_app.route("/")
    def hello_world() -> str:
        return "Hello Dosto, welcome to DevOps Zero To Hero (Junoon  Batch 9)"

    @flask_app.route("/health")
    def health() -> Tuple[Response, int]:
        return (
            jsonify(
                {
                    "status": "healthy",
                    "message": "Server is up and running",
                    "version": flask_app.config["APP_VERSION"],
                    "uptime_seconds": _uptime_seconds(),
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                }
            ),
            200,
        )

    @flask_app.route("/ready")
    def ready() -> Tuple[Response, int]:
        return (
            jsonify(
                {
                    "status": "ready",
                    "environment": flask_app.config["APP_ENV"],
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                }
            ),
            200,
        )

    @flask_app.route("/info")
    def info() -> Tuple[Response, int]:
        return (
            jsonify(
                {
                    "app": flask_app.config["APP_NAME"],
                    "environment": flask_app.config["APP_ENV"],
                    "version": flask_app.config["APP_VERSION"],
                    "hostname": socket.gethostname(),
                    "python_version": platform.python_version(),
                    "uptime_seconds": _uptime_seconds(),
                }
            ),
            200,
        )

    @flask_app.route("/metrics")
    def get_metrics() -> Response:
        total, by_status = metrics.snapshot()
        lines = [
            "# HELP flask_app_requests_total Total number of HTTP requests handled.",
            "# TYPE flask_app_requests_total counter",
            f"flask_app_requests_total {total}",
            "# HELP flask_app_requests_by_status_total HTTP requests grouped by status class.",
            "# TYPE flask_app_requests_by_status_total counter",
        ]
        for status_class in sorted(by_status):
            lines.append(
                f'flask_app_requests_by_status_total{{status="{status_class}"}} {by_status[status_class]}'
            )
        lines.extend(
            [
                "# HELP flask_app_uptime_seconds Application uptime in seconds.",
                "# TYPE flask_app_uptime_seconds gauge",
                f"flask_app_uptime_seconds {_uptime_seconds()}",
            ]
        )
        return Response("\n".join(lines) + "\n", mimetype="text/plain; version=0.0.4; charset=utf-8")

    flask_app.register_blueprint(api_v1_bp)

    return flask_app


app = create_app()
