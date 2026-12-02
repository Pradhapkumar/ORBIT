import datetime
import uuid
from typing import Any, Dict, Optional, Union
try:
    import jwt
except ImportError:
    from jose import jwt

from backend.app.core.config import settings

# Argon2 / Bcrypt hybrid hasher
try:
    from argon2 import PasswordHasher
    from argon2.exceptions import VerifyMismatchError
    _hasher = PasswordHasher(
        time_cost=2,
        memory_cost=65536,
        parallelism=2,
        hash_len=32,
        salt_len=16
    )
    _USE_ARGON2 = True
except ImportError:
    import bcrypt
    _USE_ARGON2 = False

def hash_password(password: str) -> str:
    """Hash password using Argon2id (or bcrypt fallback)."""
    if _USE_ARGON2:
        return _hasher.hash(password)
    else:
        import bcrypt
        salt = bcrypt.gensalt()
        return bcrypt.hashpw(password.encode("utf-8"), salt).decode("utf-8")

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify plain password against hashed password."""
    if not hashed_password or not plain_password:
        return False
    try:
        if hashed_password.startswith("$argon2"):
            if _USE_ARGON2:
                return _hasher.verify(hashed_password, plain_password)
            return False
        elif hashed_password.startswith("$2b$") or hashed_password.startswith("$2a$"):
            import bcrypt
            return bcrypt.checkpw(plain_password.encode("utf-8"), hashed_password.encode("utf-8"))
        else:
            # Try Argon2 then bcrypt
            if _USE_ARGON2:
                try:
                    return _hasher.verify(hashed_password, plain_password)
                except Exception:
                    pass
            import bcrypt
            return bcrypt.checkpw(plain_password.encode("utf-8"), hashed_password.encode("utf-8"))
    except Exception:
        return False

def create_access_token(
    subject: Union[str, Any],
    user_id: Union[str, uuid.UUID],
    role: str,
    hospital_id: Optional[Union[str, uuid.UUID]] = None,
    expires_delta: Optional[datetime.timedelta] = None,
    extra_claims: Optional[Dict[str, Any]] = None
) -> str:
    """Create a signed JWT access token."""
    if expires_delta:
        expire = datetime.datetime.now(datetime.timezone.utc) + expires_delta
    else:
        expire = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(
            minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
        )
    
    to_encode: Dict[str, Any] = {
        "sub": str(subject),
        "user_id": str(user_id),
        "role": role,
        "hospital_id": str(hospital_id) if hospital_id else None,
        "exp": expire,
        "iat": datetime.datetime.now(datetime.timezone.utc),
        "type": "access"
    }
    if extra_claims:
        to_encode.update(extra_claims)

    return jwt.encode(
        to_encode,
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM
    )

def create_refresh_token(
    subject: Union[str, Any],
    user_id: Union[str, uuid.UUID],
    expires_delta: Optional[datetime.timedelta] = None
) -> str:
    """Create a signed JWT refresh token."""
    if expires_delta:
        expire = datetime.datetime.now(datetime.timezone.utc) + expires_delta
    else:
        expire = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(
            days=settings.REFRESH_TOKEN_EXPIRE_DAYS
        )
    
    to_encode: Dict[str, Any] = {
        "sub": str(subject),
        "user_id": str(user_id),
        "exp": expire,
        "iat": datetime.datetime.now(datetime.timezone.utc),
        "type": "refresh"
    }

    return jwt.encode(
        to_encode,
        settings.JWT_REFRESH_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM
    )

def decode_token(token: str, is_refresh: bool = False) -> Dict[str, Any]:
    """Decode and validate a JWT token."""
    secret = settings.JWT_REFRESH_SECRET_KEY if is_refresh else settings.JWT_SECRET_KEY
    payload = jwt.decode(
        token,
        secret,
        algorithms=[settings.JWT_ALGORITHM]
    )
    expected_type = "refresh" if is_refresh else "access"
    if payload.get("type") != expected_type:
        raise jwt.InvalidTokenError(f"Invalid token type. Expected {expected_type}.")
    return payload
