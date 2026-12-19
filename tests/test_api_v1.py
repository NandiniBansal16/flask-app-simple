"""Tests for the modular `/api/v1` Flask Blueprint."""

import pytest

from app import create_app


@pytest.fixture()
def client():
    app = create_app(
        {
            "TESTING": True,
            "APP_NAME": "test-api-app",
            "APP_ENV": "testing",
            "APP_VERSION": "1.2.3",
        }
    )
    return app.test_client()


def test_api_v1_status(client):
    response = client.get("/api/v1/status")
    data = response.get_json()

    assert response.status_code == 200
    assert data["api_version"] == "v1"
    assert data["status"] == "ok"
    assert data["service"] == "test-api-app"
    assert data["environment"] == "testing"
    assert "timestamp" in data


def test_api_v1_version(client):
    response = client.get("/api/v1/version")
    data = response.get_json()

    assert response.status_code == 200
    assert data["api_version"] == "v1"
    assert data["app_version"] == "1.2.3"
    assert data["service"] == "test-api-app"


def test_api_v1_echo_get(client):
    response = client.get("/api/v1/echo?message=hello+ecs")
    data = response.get_json()

    assert response.status_code == 200
    assert data["echo"] == "hello ecs"
    assert data["length"] == len("hello ecs")
    assert data["method"] == "GET"
    assert data["request_id"] == response.headers["X-Request-ID"]


def test_api_v1_echo_post(client):
    response = client.post("/api/v1/echo", json={"message": "  ship it  "})
    data = response.get_json()

    assert response.status_code == 200
    assert data["echo"] == "ship it"
    assert data["length"] == 7
    assert data["method"] == "POST"


def test_api_v1_echo_validation_errors(client):
    assert client.get("/api/v1/echo").status_code == 400
    assert client.post("/api/v1/echo", json={"wrong": "key"}).status_code == 400
    assert client.post("/api/v1/echo", json={"message": "   "}).status_code == 400
    assert client.post("/api/v1/echo", json={"message": "x" * 501}).status_code == 400


def test_api_v1_headers_filters_sensitive_values(client):
    response = client.get(
        "/api/v1/headers",
        headers={
            "Authorization": "Bearer super-secret-token",
            "Cookie": "session=secret",
            "User-Agent": "pytest-agent/1.0",
            "X-Request-ID": "trace-abc-123",
        },
    )
    data = response.get_json()
    lower_headers = {k.lower(): v for k, v in data["headers"].items()}

    assert response.status_code == 200
    assert "authorization" not in lower_headers
    assert "cookie" not in lower_headers
    assert "user-agent" in lower_headers
    assert lower_headers["x-request-id"] == "trace-abc-123"
