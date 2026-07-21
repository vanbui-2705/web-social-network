"""Redis client initialization"""
import redis.asyncio as redis
from src.config.settings import settings

_redis: redis.Redis | None = None


async def init_redis():
    global _redis
    _redis = redis.from_url(settings.redis_url, decode_responses=True)
    await _redis.ping()
    print("OK Redis connected")


async def close_redis():
    global _redis
    if _redis:
        await _redis.aclose()
        _redis = None


def get_redis() -> redis.Redis:
    if _redis is None:
        raise RuntimeError("Redis not initialized.")
    return _redis


async def redis_ready() -> bool:
    """Return whether the initialized Redis client responds to PING."""
    if _redis is None:
        return False
    try:
        return bool(await _redis.ping())
    except Exception:
        return False
