"""Prisma database client initialization"""
import os
from prisma import Prisma

_db: Prisma | None = None


async def init_db():
    global _db
    _db = Prisma()
    await _db.connect()
    print("OK Database connected")


async def close_db():
    global _db
    if _db:
        await _db.disconnect()


def get_db() -> Prisma:
    if _db is None:
        raise RuntimeError("Database not initialized. Call init_db() first.")
    return _db
