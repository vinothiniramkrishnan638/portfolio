"""SQLAlchemy 2.0 database engine, session factory, TLS helpers, and FastAPI dependency."""

from __future__ import annotations

import logging
import ssl
from collections.abc import Generator
from pathlib import Path
from typing import Any
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

# Load .env gently so standalone scripts/tests importing database pick up local vars
# without overriding already-exported environment variables.
load_dotenv(override=False)

from app.config import settings  # noqa: E402

logger = logging.getLogger(__name__)

_SSL_QUERY_KEYS = frozenset(
    {"ssl_ca", "ssl_verify_cert", "ssl_verify_identity", "ssl-mode", "ssl_mode", "ssl"}
)


class Base(DeclarativeBase):
    """Shared declarative base for all ORM models."""


def _normalize_database_url(url: str) -> tuple[str, dict[str, str]]:
    """Normalize MySQL URL scheme for PyMySQL and strip incompatible SSL query args."""
    cleaned = (url or "").strip()
    if cleaned.lower().startswith("sqlite"):
        return cleaned, {}

    if cleaned.lower().startswith("mysql://"):
        cleaned = "mysql+pymysql://" + cleaned[len("mysql://") :]

    parts = urlsplit(cleaned)
    ssl_params: dict[str, str] = {}
    kept_params: list[tuple[str, str]] = []
    for key, value in parse_qsl(parts.query, keep_blank_values=True):
        key_lower = key.lower()
        if key_lower in _SSL_QUERY_KEYS:
            ssl_params[key_lower] = value
        else:
            kept_params.append((key, value))

    normalized_url = urlunsplit(
        (parts.scheme, parts.netloc, parts.path, urlencode(kept_params), parts.fragment)
    )
    return normalized_url, ssl_params


def _resolve_ca_file(ssl_params: dict[str, str], ssl_ca: str | None = None) -> str | None:
    """Resolve the CA bundle path from DB_SSL_CA, URL ssl_ca, or certifi."""
    configured_ca = (settings.DB_SSL_CA if ssl_ca is None else ssl_ca).strip()
    if configured_ca:
        if Path(configured_ca).is_file():
            return configured_ca
        logger.warning("DB_SSL_CA path does not exist (%s); falling back to certifi/system CAs.", configured_ca)

    url_ca = ssl_params.get("ssl_ca", "").strip()
    if url_ca and Path(url_ca).is_file():
        return url_ca

    try:
        import certifi

        bundle = certifi.where()
        if bundle and Path(bundle).is_file():
            return bundle
    except Exception:
        pass
    return None


def _build_ssl_context(
    url_host: str | None,
    ssl_params: dict[str, str],
    *,
    ssl_enabled: str | None = None,
    ssl_ca: str | None = None,
) -> ssl.SSLContext | None:
    """Build a verified TLS context for managed MySQL hosts (e.g. TiDB Cloud Starter)."""
    mode = (settings.DB_SSL_ENABLED if ssl_enabled is None else ssl_enabled).strip().lower()
    if mode == "false":
        return None

    host = (url_host or "").lower()
    explicit_disable = (
        ssl_params.get("ssl-mode")
        or ssl_params.get("ssl_mode")
        or ssl_params.get("ssl")
        or ""
    ).strip().lower() in {"disabled", "false", "0"}

    should_enable = mode == "true" or (
        mode == "auto" and not explicit_disable and ("tidbcloud.com" in host or bool(ssl_params))
    )
    if not should_enable:
        return None

    ca_file = _resolve_ca_file(ssl_params, ssl_ca=ssl_ca)
    ctx = ssl.create_default_context(cafile=ca_file)

    verify_cert = ssl_params.get("ssl_verify_cert", "").strip().lower()
    verify_identity = ssl_params.get("ssl_verify_identity", "").strip().lower()
    if verify_cert in {"false", "0"}:
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
    elif verify_identity in {"false", "0"}:
        ctx.check_hostname = False

    return ctx


def _build_engine_kwargs(
    database_url: str,
    *,
    ssl_enabled: str | None = None,
    ssl_ca: str | None = None,
) -> dict[str, Any]:
    normalized_url, ssl_params = _normalize_database_url(database_url)
    if normalized_url.lower().startswith("sqlite"):
        return {
            "connect_args": {"check_same_thread": False},
            "future": True,
        }

    kwargs: dict[str, Any] = {
        "pool_pre_ping": True,
        "pool_recycle": 3600,
        "future": True,
    }
    host = urlsplit(normalized_url).hostname
    ssl_ctx = _build_ssl_context(host, ssl_params, ssl_enabled=ssl_enabled, ssl_ca=ssl_ca)
    if ssl_ctx is not None:
        kwargs["connect_args"] = {"ssl": ssl_ctx}
    return kwargs


_normalized_database_url, _db_ssl_params = _normalize_database_url(settings.DATABASE_URL)
engine = create_engine(
    _normalized_database_url,
    **_build_engine_kwargs(settings.DATABASE_URL),
)
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False, class_=Session)


def get_database_dialect(bind: Any = None) -> str:
    """Return normalized database dialect ('mysql', 'sqlite', or driver name)."""
    target = bind if bind is not None else engine
    name = target.dialect.name.lower()
    if "mysql" in name or "mariadb" in name:
        return "mysql"
    if "sqlite" in name:
        return "sqlite"
    return name


def get_db() -> Generator[Session, None, None]:
    """Yield a scoped SQLAlchemy session and ensure cleanup."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
