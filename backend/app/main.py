"""FastAPI application entrypoint for Vinothini R's 3D AI Portfolio backend."""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import inspect, text
from sqlalchemy.engine import Engine

import app.models  # noqa: F401 - register ORM models before create_all
from app.config import settings
from app.database import Base, SessionLocal, engine
from app.routers import admin, ai, auth, public
from app.seed import apply_one_time_migrations, seed_database

_CONTACT_REPLY_COLUMNS: tuple[tuple[str, str], ...] = (
    ("reply_subject", "VARCHAR(200) NULL"),
    ("reply_body", "TEXT NULL"),
    ("replied_at", "DATETIME NULL"),
    ("reply_delivery", "VARCHAR(30) NULL"),
)


def ensure_contact_reply_columns(target_engine: Engine) -> list[str]:
    """Idempotently add reply columns to legacy contact_messages tables without data loss."""
    inspector = inspect(target_engine)
    if "contact_messages" not in inspector.get_table_names():
        return []
    existing = {col["name"] for col in inspector.get_columns("contact_messages")}
    added: list[str] = []
    with target_engine.begin() as conn:
        for col_name, col_ddl in _CONTACT_REPLY_COLUMNS:
            if col_name not in existing:
                conn.execute(text(f"ALTER TABLE contact_messages ADD COLUMN {col_name} {col_ddl}"))
                added.append(col_name)
    return added


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    """Initialize database schema and idempotent seed data on startup."""
    if settings.AUTO_CREATE_TABLES:
        Base.metadata.create_all(bind=engine)
        ensure_contact_reply_columns(engine)
    if settings.AUTO_SEED:
        db = SessionLocal()
        try:
            # Run one-time migrations BEFORE seed_database so legacy skills/slugs
            # are renamed in place rather than duplicated by seeding.
            apply_one_time_migrations(db)
            seed_database(db)
        finally:
            db.close()
    yield


app = FastAPI(
    title="Vinothini R — 3D AI Portfolio API",
    version="1.0.0",
    description=(
        "Backend API for Vinothini R's interactive 3D developer portfolio "
        "(https://vinothini-3d-portfolio.vercel.app) with multi-provider AI lab and JWT admin panel."
    ),
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(public.router)
app.include_router(auth.router)
app.include_router(admin.router)
app.include_router(ai.router)
