"""Automated tests for the Flask application."""

import pytest

from app import create_app


@pytest.fixture()
def client():
    app = create_app(
        {
            "TESTING": True,
            "APP_NAME": "test-flask-app",
            "APP_ENV": "testing",
            "APP_VERSION": "2.0.0-test",
        }
    )
    return app.test_client()


def test_index_returns_greeting_and_security_headers(client):
    response = client.get("/")

    assert response.status_code == 200
    assert "Hello Dosto, welcome to DevOps Zero To Hero" in response.get_data(as_text=True)
    assert response.headers["X-Request-ID"]
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert response.headers["X-Frame-Options"] == "DENY"
    assert response.headers["Referrer-Policy"] == "strict-origin-when-cross-origin"


def test_request_id_header_is_propagated(client):
    response = client.get("/", headers={"X-Request-ID": "custom-trace-123"})

    assert response.status_code == 200
    assert response.headers["X-Request-ID"] == "custom-trace-123"


def test_request_id_header_sanitizes_whitespace_and_truncates(client):
    response = client.get("/", headers={"X-Request-ID": "  " + ("a" * 100) + "  "})

    assert response.status_code == 200
    assert response.headers["X-Request-ID"] == "a" * 64


def test_health_endpoint(client):
    response = client.get("/health")
    data = response.get_json()

    assert response.status_code == 200
    assert data["status"] == "healthy"
    assert data["message"] == "Server is up and running"
    assert data["version"] == "2.0.0-test"
    assert isinstance(data["uptime_seconds"], (int, float))
    assert data["uptime_seconds"] >= 0
    assert "timestamp" in data


def test_ready_endpoint(client):
    response = client.get("/ready")
    data = response.get_json()

    assert response.status_code == 200
    assert data["status"] == "ready"
    assert data["environment"] == "testing"
    assert "timestamp" in data


def test_info_endpoint(client):
    response = client.get("/info")
    data = response.get_json()

    assert response.status_code == 200
    assert data["app"] == "test-flask-app"
    assert data["environment"] == "testing"
    assert data["version"] == "2.0.0-test"
    assert "hostname" in data
    assert "python_version" in data
    assert data["uptime_seconds"] >= 0


def test_metrics_endpoint_tracks_requests(client):
    client.get("/")
    client.get("/missing-route")

    response = client.get("/metrics")
    body = response.get_data(as_text=True)

    assert response.status_code == 200
    assert response.mimetype == "text/plain"
    assert "flask_app_requests_total 2" in body
    assert 'flask_app_requests_by_status_total{status="2xx"} 1' in body
    assert 'flask_app_requests_by_status_total{status="4xx"} 1' in body
    assert "flask_app_uptime_seconds" in body


def test_404_returns_json_error(client):
    response = client.get("/does-not-exist")
    data = response.get_json()

    assert response.status_code == 404
    assert data["error"] == "Not Found"
    assert data["status_code"] == 404
    assert data["request_id"] == response.headers["X-Request-ID"]


def test_405_returns_json_error(client):
    response = client.post("/")
    data = response.get_json()

    assert response.status_code == 405
    assert data["error"] == "Method Not Allowed"
    assert data["status_code"] == 405
    assert data["request_id"] == response.headers["X-Request-ID"]


def test_debug_defaults_to_false(monkeypatch):
    monkeypatch.delenv("DEBUG", raising=False)
    app = create_app()

    assert app.config["DEBUG"] is False


def test_unhandled_exception_returns_safe_json_500():
    app = create_app({"PROPAGATE_EXCEPTIONS": False})

    @app.route("/boom")
    def boom():
        raise RuntimeError("secret internal failure")

    client = app.test_client()
    response = client.get("/boom")
    data = response.get_json()

    assert response.status_code == 500
    assert data["error"] == "Internal Server Error"
    assert "secret internal failure" not in response.get_data(as_text=True)
    assert data["request_id"] == response.headers["X-Request-ID"]
