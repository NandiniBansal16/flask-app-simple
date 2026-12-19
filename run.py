"""Local development entrypoint for the Flask application."""

import os

from app import _parse_bool, create_app


if __name__ == "__main__":
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "8080"))
    debug = _parse_bool(os.getenv("DEBUG"), default=False)

    application = create_app()
    application.run(host=host, port=port, debug=debug)
