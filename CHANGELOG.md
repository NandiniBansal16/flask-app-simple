# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

- Repository tooling, deployment templates, observability, and API expansion.

## [1.0.0]

### Added

- Flask application factory (`create_app`) with environment-driven configuration.
- Structured JSON logging with `X-Request-ID` propagation and sanitization.
- Observability endpoints: `/health`, `/ready`, `/info`, and `/metrics`.
- Thread-safe in-memory request metrics.
- Safe JSON error handlers for `4xx` and `5xx` responses.
- Hardened multi-stage `Dockerfile` running Gunicorn as a non-root user on port `8080`.
- `docker-compose.yml`, `.dockerignore`, `.env.example`, and `.gitignore`.
- Pytest test suite, `pyproject.toml`, and GitHub Actions CI workflow.
- Expanded `README.md` with ECS deployment guidance.

### Changed

- Upgraded dependencies to `Flask==3.0.3`, `Werkzeug==3.0.6`, and added `gunicorn==23.0.0`.
- Changed `DEBUG` default from `true` to `false`.
