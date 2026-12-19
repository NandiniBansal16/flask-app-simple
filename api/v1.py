"""Versioned REST API Blueprint (`/api/v1`)."""

from datetime import datetime, timezone
from typing import Tuple

from flask import Blueprint, Response, current_app, g, jsonify, request

api_v1_bp = Blueprint("api_v1", __name__, url_prefix="/api/v1")

_SAFE_HEADER_ALLOWLIST = {
    "accept",
    "content-type",
    "user-agent",
    "x-request-id",
    "x-forwarded-for",
    "x-forwarded-proto",
}
_MAX_ECHO_MESSAGE_LENGTH = 500


@api_v1_bp.route("/status", methods=["GET"])
def status() -> Tuple[Response, int]:
    """Return service status summary for API v1 clients."""
    return (
        jsonify(
            {
                "api_version": "v1",
                "status": "ok",
                "service": current_app.config["APP_NAME"],
                "environment": current_app.config["APP_ENV"],
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }
        ),
        200,
    )


@api_v1_bp.route("/version", methods=["GET"])
def version() -> Tuple[Response, int]:
    """Return application and API version metadata."""
    return (
        jsonify(
            {
                "api_version": "v1",
                "app_version": current_app.config["APP_VERSION"],
                "service": current_app.config["APP_NAME"],
            }
        ),
        200,
    )


@api_v1_bp.route("/echo", methods=["GET", "POST"])
def echo() -> Tuple[Response, int]:
    """Echo back validated message input from query string or JSON body."""
    if request.method == "GET":
        message = request.args.get("message", "")
        if not message:
            return (
                jsonify({"error": "Bad Request", "message": "Query parameter 'message' is required."}),
                400,
            )
    else:
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict) or not isinstance(payload.get("message"), str):
            return (
                jsonify({"error": "Bad Request", "message": "JSON body with string 'message' is required."}),
                400,
            )
        message = payload["message"]

    message = message.strip()
    if not message or len(message) > _MAX_ECHO_MESSAGE_LENGTH:
        return (
            jsonify(
                {
                    "error": "Bad Request",
                    "message": f"'message' must be between 1 and {_MAX_ECHO_MESSAGE_LENGTH} characters.",
                }
            ),
            400,
        )

    return (
        jsonify(
            {
                "echo": message,
                "length": len(message),
                "method": request.method,
                "request_id": g.get("request_id"),
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }
        ),
        200,
    )


@api_v1_bp.route("/headers", methods=["GET"])
def safe_headers() -> Tuple[Response, int]:
    """Return a safe allowlisted subset of incoming request headers."""
    filtered = {
        key: value for key, value in request.headers.items() if key.lower() in _SAFE_HEADER_ALLOWLIST
    }
    return jsonify({"headers": filtered, "request_id": g.get("request_id")}), 200
