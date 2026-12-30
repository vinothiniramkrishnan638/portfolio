"""Password hashing (stdlib scrypt, Python 3.14-friendly) and JWT Bearer auth."""

from __future__ import annotations

import base64
import hashlib
import hmac
import logging
import secrets
from datetime import datetime, timedelta, timezone
from typing import Any

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models import AdminUser

logger = logging.getLogger(__name__)

_DEFAULT_DEV_SECRET = "dev-only-insecure-secret-change-in-production-vinothini-portfolio"
_SCRYPT_N = 16384
_SCRYPT_R = 8
_SCRYPT_P = 1
_SCRYPT_DKLEN = 32

_bearer_scheme = HTTPBearer(auto_error=False)
_warned_secret = False


def _get_jwt_secret() -> str:
    """Return configured JWT secret while logging warnings for unsafe dev values."""
    global _warned_secret
    secret = (settings.JWT_SECRET_KEY or "").strip()
    if not secret:
        if not _warned_secret:
            logger.warning(
                "JWT_SECRET_KEY is empty; falling back to an insecure dev-only key. "
                "Set JWT_SECRET_KEY in your environment for production."
            )
            _warned_secret = True
        return _DEFAULT_DEV_SECRET
    if secret == _DEFAULT_DEV_SECRET or len(secret) < 32:
        if not _warned_secret:
            logger.warning(
                "JWT_SECRET_KEY is using a default or short (<32 chars) secret. "
                "Use a strong random secret in production."
            )
            _warned_secret = True
    return secret


def hash_password(password: str) -> str:
    """Hash a plaintext password using stdlib hashlib.scrypt."""
    if not isinstance(password, str) or not password:
        raise ValueError("Password must be a non-empty string.")
    salt = secrets.token_bytes(16)
    derived = hashlib.scrypt(
        password.encode("utf-8"),
        salt=salt,
        n=_SCRYPT_N,
        r=_SCRYPT_R,
        p=_SCRYPT_P,
        dklen=_SCRYPT_DKLEN,
    )
    salt_b64 = base64.b64encode(salt).decode("ascii")
    hash_b64 = base64.b64encode(derived).decode("ascii")
    return f"scrypt${_SCRYPT_N}${_SCRYPT_R}${_SCRYPT_P}${salt_b64}${hash_b64}"


def verify_password(plain_password: str, password_hash: str) -> bool:
    """Verify a plaintext password against a stored scrypt hash."""
    if not plain_password or not password_hash:
        return False
    try:
        parts = password_hash.split("$")
        if len(parts) != 6 or parts[0] != "scrypt":
            return False
        n = int(parts[1])
        r = int(parts[2])
        p = int(parts[3])
        salt = base64.b64decode(parts[4].encode("ascii"))
        expected = base64.b64decode(parts[5].encode("ascii"))
        derived = hashlib.scrypt(
            plain_password.encode("utf-8"),
            salt=salt,
            n=n,
            r=r,
            p=p,
            dklen=len(expected),
        )
        return hmac.compare_digest(derived, expected)
    except Exception:
        return False


def create_access_token(data: dict[str, Any], expires_delta: timedelta | None = None) -> str:
    """Create a signed JWT access token."""
    payload = data.copy()
    now = datetime.now(timezone.utc)
    expire = now + (expires_delta or timedelta(minutes=settings.JWT_EXPIRE_MINUTES))
    payload.update({"iat": now, "exp": expire})
    return jwt.encode(payload, _get_jwt_secret(), algorithm=settings.JWT_ALGORITHM)


def get_current_admin(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer_scheme),
    db: Session = Depends(get_db),
) -> AdminUser:
    """FastAPI dependency that validates a Bearer JWT and returns the AdminUser."""
    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or missing authentication token.",
        headers={"WWW-Authenticate": "Bearer"},
    )
    if credentials is None or credentials.scheme.lower() != "bearer" or not credentials.credentials:
        raise unauthorized

    try:
        payload = jwt.decode(
            credentials.credentials,
            _get_jwt_secret(),
            algorithms=[settings.JWT_ALGORITHM],
        )
        subject = payload.get("sub")
        if subject is None:
            raise unauthorized
        admin_id = int(subject)
    except (jwt.InvalidTokenError, ValueError, TypeError):
        raise unauthorized

    admin = db.query(AdminUser).filter(AdminUser.id == admin_id).first()
    if admin is None:
        raise unauthorized
    return admin
