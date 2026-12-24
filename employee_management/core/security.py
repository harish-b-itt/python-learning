import hashlib
import secrets
from pwdlib import PasswordHash
from datetime import datetime, timedelta, timezone
import jwt
from .config import settings
import secrets


password_hash = PasswordHash.recommended() #Creates an hashing object which helps us to has the pass


def hash_password(password: str) -> str:

    return password_hash.hash(password) # used argon2id for hashing the password

DUMMY_PASSWORD_HASH = hash_password(secrets.token_urlsafe(32))

def verify_password(
    plain_password: str,
    hashed_password: str
) -> bool:

    return password_hash.verify(
        plain_password,
        hashed_password
    ) #verifys by converting the password with new hash value and compares it and then returns if tru

def create_access_token(user_id: int) -> str:
    now = datetime.now(timezone.utc)

    payload = {
        "sub": str(user_id),
        "iat": now,
        "exp": now + timedelta(
            minutes=settings.access_token_expire_minutes
        ),
        "type": "access"
    }

    return jwt.encode(
        payload,
        settings.jwt_secret_key.get_secret_value(),
        algorithm=settings.jwt_algorithm
    )


def decode_access_token(token: str) -> int:
    payload = jwt.decode(
        token,
        settings.jwt_secret_key.get_secret_value(),
        algorithms=[settings.jwt_algorithm],
        options={"require": ["sub", "iat", "exp", "type"]}
    )

    if payload["type"] != "access":
        raise jwt.InvalidTokenError("Invalid token type")

    try:
        user_id = int(payload["sub"])
    except (ValueError, TypeError) as exc:
        raise jwt.InvalidTokenError("Invalid user ID") from exc

    if user_id <= 0:
        raise jwt.InvalidTokenError("Invalid user ID")

    return user_id



def generate_refresh_token() -> str:
    return secrets.token_urlsafe(32)


def hash_refresh_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()