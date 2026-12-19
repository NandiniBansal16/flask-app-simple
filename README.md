# flask-app-Simple

Production-ready Flask application packaged with Gunicorn, structured JSON logging, observability endpoints, automated tests, CI, and a hardened multi-stage Docker image ready for AWS ECS.

## Features

- **Application Factory (`create_app`)**: Clean, testable structure while keeping `from app import app` backwards-compatible for Gunicorn and existing scripts.
- **Observability Endpoints**: Health (`/health`), readiness (`/ready`), runtime metadata (`/info`), and Prometheus-format metrics (`/metrics`).
- **Structured JSON Logging**: Single-line JSON request logs on stdout with `X-Request-ID` propagation, latency tracking, and CloudWatch/ECS compatibility.
- **Security Hardening**: Non-root container user, `DEBUG=false` by default, standard security headers, and safe JSON error responses (no leaked stack traces).
- **Production WSGI**: Gunicorn with configurable workers, threads, and timeout, plus graceful `SIGTERM` handling (`exec gunicorn`).
- **CI Pipeline**: GitHub Actions workflow running `ruff`, `pytest` with coverage, Docker image build, and container smoke tests.

## Project Structure

```text
.
├── .github/workflows/ci.yml   # Lint, test, Docker build & smoke test CI
├── tests/test_app.py          # Pytest suite for routes, headers & error handling
├── .dockerignore              # Keeps Docker build context minimal
├── .env.example               # Documented environment variables
├── .gitignore                 # Python, env, IDE, and test artifact ignores
├── Dockerfile                 # Hardened multi-stage image running Gunicorn
├── docker-compose.yml         # Local containerized development setup
├── pyproject.toml             # Pytest and Ruff configuration
├── requirements.txt           # Production dependencies (Flask, Werkzeug, Gunicorn)
├── requirements-dev.txt       # Development dependencies (pytest, coverage, ruff)
├── app.py                     # Flask app factory, middleware, routes & metrics
├── run.py                     # Local development server entrypoint
└── README.md
```

## API Endpoints

| Endpoint | Method | Description |
| --- | --- | --- |
| `/` | `GET` | Returns the welcome greeting message. |
| `/health` | `GET` | Liveness probe returning status, message, version, uptime, and UTC timestamp. |
| `/ready` | `GET` | Readiness probe returning environment and UTC timestamp. |
| `/info` | `GET` | Returns app metadata (name, environment, version, hostname, Python version, uptime). |
| `/metrics` | `GET` | Exposes Prometheus-compatible request count and uptime metrics (`text/plain`). |

All responses include:
- `X-Request-ID` (echoed from the request if provided, or generated as a UUID)
- `X-Content-Type-Options: nosniff`
- `X-Frame-Options: DENY`
- `Referrer-Policy: strict-origin-when-cross-origin`

## Environment Variables

Copy `.env.example` to `.env` or pass variables directly in your container/ECS task definition:

| Variable | Default | Description |
| --- | --- | --- |
| `APP_NAME` | `flask-app-simple` | Service name shown in `/info`. |
| `APP_ENV` | `development` (`production` in Docker) | Runtime environment label. |
| `APP_VERSION` | `1.0.0` | Application version label. |
| `LOG_LEVEL` | `INFO` | Python logging level (`DEBUG`, `INFO`, `WARNING`, `ERROR`). |
| `DEBUG` | `false` | Enables Flask debug mode in `run.py` only. Keep `false` in production. |
| `HOST` | `0.0.0.0` | Bind host for `run.py`. |
| `PORT` | `8080` | Listening port for both `run.py` and Gunicorn in Docker. |
| `GUNICORN_WORKERS` | `2` | Number of Gunicorn worker processes. |
| `GUNICORN_THREADS` | `4` | Number of threads per Gunicorn worker. |
| `GUNICORN_TIMEOUT` | `60` | Worker timeout in seconds. |

## Local Development

```bash
python -m venv .venv
# Linux/macOS:
source .venv/bin/activate
# Windows PowerShell:
# .venv\Scripts\Activate.ps1

pip install -r requirements-dev.txt
python run.py
```

### Run Linting and Tests

```bash
ruff check .
pytest -v --cov=app --cov-report=term-missing
```

## Docker & Docker Compose

### Using Docker Compose

```bash
docker compose up --build
```

### Using Docker CLI

```bash
docker build -t flask-app-simple .
docker run --rm -p 8080:8080 --name flask-app flask-app-simple
```

> **Note:** The container runs as a non-root user and listens on port `8080`. If you want to expose port `80` on the host, run with `-p 80:8080`.

## AWS ECS Deployment Notes

- **Container Port:** `8080` (map host/load balancer traffic on port `80` or `443` to target group port `8080`).
- **ALB Health Check Path:** `/health` (expects HTTP `200`).
- **Logs:** Structured JSON logs are written directly to `stdout`/`stderr` for seamless Amazon CloudWatch Logs ingestion.
- **Shutdown:** Gunicorn runs via `exec` so ECS `SIGTERM` signals trigger graceful shutdowns.
