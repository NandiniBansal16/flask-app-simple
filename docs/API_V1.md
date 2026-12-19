# API v1 Reference

All versioned endpoints are served under `/api/v1` via the modular Flask Blueprint in `api/v1.py`.

## Endpoints

### `GET /api/v1/status`
Returns service health summary and environment metadata.

```bash
curl http://localhost:8080/api/v1/status
```

### `GET /api/v1/version`
Returns API version and application version.

```bash
curl http://localhost:8080/api/v1/version
```

### `GET /api/v1/echo?message=<text>`
Echoes back a validated query string message (1–500 characters).

```bash
curl "http://localhost:8080/api/v1/echo?message=hello"
```

### `POST /api/v1/echo`
Echoes back a validated JSON message payload (1–500 characters).

```bash
curl -X POST http://localhost:8080/api/v1/echo \
  -H "Content-Type: application/json" \
  -d '{"message": "hello ecs"}'
```

### `GET /api/v1/headers`
Returns a safe allowlisted subset of incoming request headers (`Accept`, `Content-Type`, `User-Agent`, `X-Request-ID`, `X-Forwarded-For`, `X-Forwarded-Proto`). Sensitive headers such as `Authorization` and `Cookie` are excluded.
