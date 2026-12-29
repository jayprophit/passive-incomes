"""Production hardening helpers for Passive Incomes local-first apps (stdlib only).

Defaults are local-only. Production mode requires explicit credentials and TLS or
a reviewed TLS-terminating reverse proxy. These controls are a baseline, not an
independent security certification or penetration test.
"""
from __future__ import annotations

import base64
import hmac
import os
import threading
import time

APP_ENV = os.environ.get("APP_ENV", "development").strip().lower()
REQUIRE_AUTH = os.environ.get("APP_REQUIRE_AUTH", "1" if APP_ENV == "production" else "0").strip() == "1"
AUTH_USER = os.environ.get("APP_AUTH_USER", "")
AUTH_PASSWORD = os.environ.get("APP_AUTH_PASSWORD", "")
AUTH_TOKEN = os.environ.get("APP_AUTH_TOKEN", "")
RATE_LIMIT_PER_MIN = int(os.environ.get("APP_RATE_LIMIT_PER_MIN", "120") or "120")

SECURITY_HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "no-referrer",
    "Permissions-Policy": "geolocation=(), camera=(), microphone=()",
    "Cache-Control": "no-store",
    "Content-Security-Policy": "default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; script-src 'self'; connect-src 'self'; frame-ancestors 'none'; base-uri 'self'; form-action 'self'",
}

_lock = threading.Lock()
_hits: dict[tuple[str, int], int] = {}
LOOPBACK = {"127.0.0.1", "localhost", "::1"}


def reset_rate_limits() -> None:
    with _lock:
        _hits.clear()


def credentials_configured() -> bool:
    basic = bool(AUTH_USER and AUTH_PASSWORD)
    bearer = bool(AUTH_TOKEN)
    return basic or bearer


def check_auth(headers):
    """Return (ok, extra_headers). Supports Basic (browser prompt) or Bearer token."""
    if not REQUIRE_AUTH:
        return True, {}
    value = headers.get("Authorization", "") if hasattr(headers, "get") else ""
    if value.startswith("Basic ") and AUTH_USER and AUTH_PASSWORD:
        try:
            decoded = base64.b64decode(value[6:].strip(), validate=True).decode("utf-8")
            user, password = decoded.split(":", 1)
            if hmac.compare_digest(user, AUTH_USER) and hmac.compare_digest(password, AUTH_PASSWORD):
                return True, {}
        except Exception:
            pass
    if value.startswith("Bearer ") and AUTH_TOKEN:
        token = value[7:].strip()
        if hmac.compare_digest(token, AUTH_TOKEN):
            return True, {}
    return False, {"WWW-Authenticate": 'Basic realm="Passive Incomes local app", charset="UTF-8"'}


def rate_limit_ok(client_ip: str, now: float | None = None) -> bool:
    """Fixed one-minute window per client IP (in-memory; restart resets counts)."""
    now = time.time() if now is None else now
    window = int(now // 60)
    key = (str(client_ip), window)
    with _lock:
        if len(_hits) > 5000:
            _hits.clear()
        _hits[key] = _hits.get(key, 0) + 1
        return _hits[key] <= RATE_LIMIT_PER_MIN


def validate_startup(host: str, tls_enabled: bool) -> list[str]:
    """Return blocking configuration problems (empty list = allowed to start)."""
    problems: list[str] = []
    local_only = host in LOOPBACK
    if REQUIRE_AUTH and not credentials_configured():
        problems.append("APP_REQUIRE_AUTH=1 requires APP_AUTH_USER+APP_AUTH_PASSWORD or APP_AUTH_TOKEN")
    if APP_ENV == "production" and not REQUIRE_AUTH:
        problems.append("APP_ENV=production requires APP_REQUIRE_AUTH=1 and credentials")
    if not local_only and not REQUIRE_AUTH and os.environ.get("APP_ALLOW_INSECURE", "0") != "1":
        problems.append("non-loopback binding requires authentication or APP_ALLOW_INSECURE=1 (not recommended)")
    if APP_ENV == "production" and not local_only and not tls_enabled and os.environ.get("APP_TLS_TERMINATED", "0") != "1":
        problems.append("APP_ENV=production non-loopback binding requires --certfile/--keyfile or APP_TLS_TERMINATED=1 behind a reviewed TLS proxy")
    return problems
