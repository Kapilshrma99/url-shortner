import hashlib
import re
from datetime import datetime, timedelta, timezone
from urllib.parse import urlparse

import jwt

from backend.shared.config import settings


BLOCKED_PATTERNS = [
    "malware",
    "phishing",
    "bit.ly-login",
]


def normalize_url(url: str) -> str:
    parsed = urlparse(url.strip())
    if not parsed.scheme or not parsed.netloc:
        raise ValueError("URL must include a valid scheme and hostname")
    return parsed.geturl()


def is_malicious_url(url: str) -> bool:
    lowered = url.lower()
    return any(pattern in lowered for pattern in BLOCKED_PATTERNS)


def is_valid_alias(alias: str) -> bool:
    return bool(re.fullmatch(r"[A-Za-z0-9_-]{3,32}", alias))


def hash_ip(ip: str | None) -> str | None:
    if not ip:
        return None
    return hashlib.sha256(ip.encode("utf-8")).hexdigest()


def hash_password(password: str, salt: str | None = None) -> str:
    salt = salt or hashlib.sha256(str(datetime.now(timezone.utc).timestamp()).encode("utf-8")).hexdigest()[:16]
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 100000)
    return f"{salt}${digest.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    try:
        salt, expected = stored_hash.split("$", 1)
    except ValueError:
        return False
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 100000)
    return digest.hex() == expected


def create_access_token(user_id: int, email: str) -> str:
    expires_at = datetime.now(timezone.utc) + timedelta(minutes=settings.access_token_expire_minutes)
    payload = {
        "sub": str(user_id),
        "email": email,
        "exp": expires_at,
    }
    return jwt.encode(payload, settings.secret_key, algorithm=settings.jwt_algorithm)


def decode_access_token(token: str) -> dict:
    return jwt.decode(token, settings.secret_key, algorithms=[settings.jwt_algorithm])
