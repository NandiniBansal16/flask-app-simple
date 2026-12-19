"""Cross-platform smoke test script using only the Python standard library."""

import argparse
import sys
import time
import urllib.error
import urllib.request
from typing import Tuple


def _fetch(url: str, timeout: float = 3.0) -> Tuple[int, str]:
    with urllib.request.urlopen(url, timeout=timeout) as response:
        return response.status, response.read().decode("utf-8", errors="replace")


def wait_for_health(base_url: str, retries: int, delay: float) -> None:
    health_url = f"{base_url}/health"
    last_error = ""
    for attempt in range(1, retries + 1):
        try:
            status, body = _fetch(health_url)
            if status == 200 and "healthy" in body:
                print(f"[OK] Health check ready on attempt {attempt}/{retries}")
                return
            last_error = f"Unexpected response: HTTP {status} - {body[:120]}"
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            last_error = str(exc)
        time.sleep(delay)
    raise RuntimeError(f"Service did not become healthy at {health_url}: {last_error}")


def run_checks(base_url: str) -> None:
    checks = [
        ("/", "Hello Dosto"),
        ("/health", "healthy"),
        ("/ready", "ready"),
        ("/info", "flask-app-simple"),
        ("/metrics", "flask_app_requests_total"),
    ]
    for path, expected_text in checks:
        url = f"{base_url}{path}"
        status, body = _fetch(url)
        if status != 200:
            raise AssertionError(f"{path} returned HTTP {status}, expected 200")
        if expected_text not in body:
            raise AssertionError(f"{path} response missing expected text: {expected_text!r}")
        print(f"[OK] {path} -> HTTP {status}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Smoke test running flask-app-simple endpoints.")
    parser.add_argument("--base-url", default="http://127.0.0.1:8080", help="Target service base URL.")
    parser.add_argument("--retries", type=int, default=15, help="Health check retry attempts.")
    parser.add_argument("--delay", type=float, default=1.0, help="Seconds between retries.")
    args = parser.parse_args()

    base_url = args.base_url.rstrip("/")
    try:
        wait_for_health(base_url, args.retries, args.delay)
        run_checks(base_url)
    except Exception as exc:
        print(f"[FAIL] {exc}", file=sys.stderr)
        return 1

    print("[DONE] All smoke tests passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
