from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import secrets
import time
from typing import Any

DEFAULT_TOKEN_EXPIRES_SECONDS = 60 * 60 * 24 * 7
PASSWORD_HASH_PREFIX = "pbkdf2_sha256"
PASSWORD_HASH_ITERATIONS = 260000


def hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        PASSWORD_HASH_ITERATIONS,
    )
    return f"{PASSWORD_HASH_PREFIX}${PASSWORD_HASH_ITERATIONS}${salt}${_base64url_encode(digest)}"


def verify_password(password: str, stored_hash: str) -> bool:
    if stored_hash.startswith(f"{PASSWORD_HASH_PREFIX}$"):
        try:
            _, iterations_text, salt, digest_text = stored_hash.split("$", maxsplit=3)
            iterations = int(iterations_text)
        except (ValueError, TypeError):
            return False

        candidate_digest = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt.encode("utf-8"),
            iterations,
        )
        return hmac.compare_digest(_base64url_encode(candidate_digest), digest_text)

    if stored_hash.startswith(("$2a$", "$2b$", "$2y$")):
        try:
            import bcrypt
        except ImportError:
            return False
        return bcrypt.checkpw(password.encode("utf-8"), stored_hash.encode("utf-8"))

    return False


def issue_access_token(payload: dict[str, Any], expires_in_seconds: int | None = None) -> tuple[str, int]:
    ttl = expires_in_seconds if expires_in_seconds is not None else _resolve_token_ttl()
    now = int(time.time())
    body = {**payload, "iat": now, "exp": now + ttl}
    encoded_payload = _base64url_encode(
        json.dumps(body, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    )
    signature = hmac.new(
        _resolve_token_secret().encode("utf-8"),
        encoded_payload.encode("utf-8"),
        hashlib.sha256,
    ).digest()
    token = f"{encoded_payload}.{_base64url_encode(signature)}"
    return token, ttl


def verify_access_token(token: str) -> dict[str, Any] | None:
    try:
        encoded_payload, encoded_signature = token.split(".", maxsplit=1)
    except ValueError:
        return None

    expected_signature = hmac.new(
        _resolve_token_secret().encode("utf-8"),
        encoded_payload.encode("utf-8"),
        hashlib.sha256,
    ).digest()
    try:
        provided_signature = _base64url_decode(encoded_signature)
    except (ValueError, TypeError):
        return None
    if not hmac.compare_digest(expected_signature, provided_signature):
        return None

    try:
        payload = json.loads(_base64url_decode(encoded_payload).decode("utf-8"))
    except (ValueError, json.JSONDecodeError, UnicodeDecodeError):
        return None
    if not isinstance(payload, dict):
        return None

    expires_at = payload.get("exp")
    if not isinstance(expires_at, int):
        return None
    if expires_at < int(time.time()):
        return None

    return payload


def _resolve_token_secret() -> str:
    return "ZhihangProjectSecretKeyMustBeVeryLongAndSecure_ZhihangProjectSecretKeyMustBeVeryLongAndSecure"


def _resolve_token_ttl() -> int:
    configured = os.getenv("AUTH_TOKEN_EXPIRES_SECONDS", str(DEFAULT_TOKEN_EXPIRES_SECONDS)).strip()
    try:
        ttl = int(configured)
    except ValueError:
        ttl = DEFAULT_TOKEN_EXPIRES_SECONDS
    return max(ttl, 300)


def _base64url_encode(value: bytes) -> str:
    return base64.urlsafe_b64encode(value).rstrip(b"=").decode("ascii")


def _base64url_decode(value: str) -> bytes:
    padding = "=" * ((4 - len(value) % 4) % 4)
    return base64.urlsafe_b64decode((value + padding).encode("ascii"))
