import hmac
import time
from collections import defaultdict, deque
from functools import wraps
from hashlib import sha256

from flask import current_app, jsonify, request


class InMemoryRateLimiter:
    """Small in-memory rate limiter for demo/single-process deployments."""

    def __init__(self):
        self._hits = defaultdict(deque)

    def allow(self, key: str, limit_per_minute: int) -> bool:
        now = time.time()
        window_start = now - 60
        hits = self._hits[key]
        while hits and hits[0] < window_start:
            hits.popleft()
        if len(hits) >= limit_per_minute:
            return False
        hits.append(now)
        return True


rate_limiter = InMemoryRateLimiter()


def _safe_compare(left: str, right: str) -> bool:
    return hmac.compare_digest(left or "", right or "")


def verify_hmac_signature(raw_body: bytes) -> tuple[bool, str]:
    secret = current_app.config.get("INGESTION_HMAC_SECRET", "")
    if not secret:
        return True, "hmac_disabled"

    timestamp = request.headers.get("X-Timestamp", "")
    signature = request.headers.get("X-Signature", "")
    if not timestamp or not signature:
        return False, "missing_hmac_headers"

    try:
        ts = int(timestamp)
    except ValueError:
        return False, "invalid_timestamp"

    # Five minute replay window.
    if abs(int(time.time()) - ts) > 300:
        return False, "timestamp_outside_allowed_window"

    message = timestamp.encode("utf-8") + b"." + raw_body
    expected = hmac.new(secret.encode("utf-8"), message, sha256).hexdigest()

    # Accept both raw hex and sha256=<hex> formats.
    provided = signature.removeprefix("sha256=")
    if not _safe_compare(expected, provided):
        return False, "invalid_signature"
    return True, "hmac_valid"


def require_ingestion_auth(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        identity = request.headers.get("X-API-Key") or request.remote_addr or "unknown"
        if not rate_limiter.allow(identity, current_app.config["INGESTION_RATE_LIMIT_PER_MINUTE"]):
            return jsonify({"error": "rate_limit_exceeded"}), 429

        if not current_app.config.get("REQUIRE_INGESTION_AUTH", True):
            return fn(*args, **kwargs)

        expected_key = current_app.config.get("INGESTION_API_KEY", "")
        provided_key = request.headers.get("X-API-Key", "")
        if not expected_key:
            return jsonify({
                "error": "server_auth_not_configured",
                "message": "Set INGESTION_API_KEY or disable REQUIRE_INGESTION_AUTH for local testing."
            }), 500

        if not _safe_compare(expected_key, provided_key):
            return jsonify({"error": "unauthorized", "message": "Invalid or missing X-API-Key."}), 401

        raw_body = request.get_data(cache=True)
        ok, reason = verify_hmac_signature(raw_body)
        if not ok:
            return jsonify({"error": "invalid_hmac", "reason": reason}), 401

        return fn(*args, **kwargs)

    return wrapper
