# Nginx Reverse Proxy Setup

Runs Nginx on port `80` in front of the non-root Gunicorn `web` container (`8080`) with:

- HTTP keepalive upstream pooling
- Gzip compression for text and JSON responses
- Per-IP request rate limiting (`10r/s`, burst `20`)
- Forwarded headers and `X-Request-ID` tracing
- Quiet access logging on `/health`

## Usage

```bash
docker compose -f docker-compose.yml -f deploy/nginx/docker-compose.nginx.yml up --build
```

Then visit `http://localhost/`.
