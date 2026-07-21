"""Prisma database client initialization.

The generated Prisma client is imported lazily so tooling and unit tests can
import the FastAPI application before ``prisma generate`` has been run.
"""
from __future__ import annotations

from datetime import timedelta
from typing import Any

from src.config.settings import settings

_db: Any | None = None


async def init_db():
    global _db
    try:
        from prisma import Prisma
    except ImportError as exc:
        raise RuntimeError(
            "Prisma client is unavailable. Install dependencies and run "
            "`prisma generate --schema prisma/schema.prisma`."
        ) from exc
    _db = Prisma(
        datasource={"url": settings.database_url},
        connect_timeout=timedelta(seconds=10),
    )
    await _db.connect()
    print("OK Database connected")


async def close_db():
    global _db
    if _db:
        await _db.disconnect()
        _db = None


def get_db() -> Any:
    if _db is None:
        raise RuntimeError("Database not initialized. Call init_db() first.")
    return _db


async def database_ready() -> bool:
    """Return whether the initialized database accepts a trivial query."""
    if _db is None:
        return False
    try:
        await _db.query_raw("SELECT 1")
    except Exception:
        return False
    return True
