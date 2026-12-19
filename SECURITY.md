# Security Policy

## Supported Versions

| Version | Supported |
| --- | --- |
| `1.x` | Yes |
| `< 1.0` | No |

## Reporting a Vulnerability

Please **do not** open a public GitHub issue for security vulnerabilities.

Instead:

1. Use GitHub's **Security → Report a vulnerability** (private vulnerability reporting) if enabled on the repository.
2. Include a clear description, reproduction steps, affected versions/files, and potential impact.

We aim to acknowledge reports within 48 hours and provide remediation guidance or a patch as quickly as possible.

## Security Practices

- Non-root Docker runtime user (`appuser`)
- `DEBUG` disabled by default
- Standard HTTP security headers on all responses
- Safe JSON error responses that avoid leaking stack traces
- Automated dependency, SAST, and container vulnerability checks in CI
