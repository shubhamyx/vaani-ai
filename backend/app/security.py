import uuid
from datetime import datetime, timedelta, timezone
import hashlib
import secrets
import jwt
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerifyMismatchError

from app import config
API_KEY_PREFIX = "vk_live_"


if not config.JWT_SECRET:
    raise RuntimeError("JWT_SECRET is missing. Check backend/.env")

_hasher = PasswordHasher()
# Used to waste the same time when an email doesn't exist (see burn_time).
_DUMMY_HASH = _hasher.hash("not-a-real-password")


def hash_password(password: str) -> str:
    return _hasher.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return _hasher.verify(password_hash, password)
    except (VerifyMismatchError, InvalidHashError):
        return False


def burn_time(password: str) -> None:
    """
    Login for an unknown email would return instantly, while a known email
    takes ~50 ms to hash. That difference lets attackers discover which
    emails have accounts. Hashing anyway makes both cases take the same time.
    """
    verify_password(password, _DUMMY_HASH)


def create_access_token(user_id: uuid.UUID) -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(user_id),  # "subject": who this token is about
        "iat": now,           # issued at
        "exp": now + timedelta(minutes=config.JWT_EXPIRE_MINUTES),  # expiry
    }
    return jwt.encode(payload, config.JWT_SECRET, algorithm="HS256")


def decode_access_token(token: str) -> uuid.UUID | None:
    """Returns the user id if the token is valid and not expired, else None."""
    try:
        payload = jwt.decode(token, config.JWT_SECRET, algorithms=["HS256"])
        return uuid.UUID(payload["sub"])
    except (jwt.PyJWTError, KeyError, ValueError):
        return None

def generate_api_key() -> tuple[str, str, str]:
    """Returns (full_key, display_prefix, sha256_hash). Show full_key once, store the other two."""
    full_key = API_KEY_PREFIX + secrets.token_urlsafe(32)
    return full_key, full_key[:16], hash_api_key(full_key)


def hash_api_key(key: str) -> str:
    return hashlib.sha256(key.encode()).hexdigest()