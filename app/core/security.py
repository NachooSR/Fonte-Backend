import base64
from datetime import datetime, timedelta, timezone
import hmac
import hashlib
import os
import secrets

import jwt


PBKDF2_ITERATIONS = 600_000
JWT_ALGORITHM = "HS256"


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        PBKDF2_ITERATIONS,
    )

    encoded_salt = base64.b64encode(salt).decode("ascii")
    encoded_hash = base64.b64encode(password_hash).decode("ascii")

    return f"pbkdf2_sha256${PBKDF2_ITERATIONS}${encoded_salt}${encoded_hash}"


def verify_password(password: str, encoded_password: str) -> bool:
    try:
        algorithm, iterations_text, encoded_salt, encoded_hash = encoded_password.split("$", 3)
        if algorithm != "pbkdf2_sha256":
            return False

        iterations = int(iterations_text)
        salt = base64.b64decode(encoded_salt, validate=True)
        expected_hash = base64.b64decode(encoded_hash, validate=True)
    except (TypeError, ValueError):
        return False

    candidate_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        iterations,
    )
    return hmac.compare_digest(candidate_hash, expected_hash)


def create_access_token(user_id: int) -> str:
    now = datetime.now(timezone.utc)
    expires_at = now + timedelta(minutes=_access_token_expire_minutes())
    payload = {
        "sub": str(user_id),
        "iat": now,
        "exp": expires_at,
    }
    return jwt.encode(payload, _jwt_secret_key(), algorithm=JWT_ALGORITHM)


def decode_access_token(token: str) -> int:
    payload = jwt.decode(
        token,
        _jwt_secret_key(),
        algorithms=[JWT_ALGORITHM],
    )
    return int(payload["sub"])


def _jwt_secret_key() -> str:
    secret_key = os.getenv("JWT_SECRET_KEY")
    if secret_key is None or len(secret_key) < 32:
        raise RuntimeError("JWT_SECRET_KEY must contain at least 32 characters")
    return secret_key


def _access_token_expire_minutes() -> int:
    value = int(os.getenv("JWT_ACCESS_TOKEN_EXPIRE_MINUTES", "30"))
    if value <= 0:
        raise RuntimeError("JWT_ACCESS_TOKEN_EXPIRE_MINUTES must be greater than zero")
    return value
