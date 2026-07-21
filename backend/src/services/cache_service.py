"""Small JSON cache layer with channel-scoped invalidation."""
import json

from src.config.redis_client import get_redis
from src.config.settings import settings


async def cache_get(key: str):
    raw = await get_redis().get(key)
    return json.loads(raw) if raw else None


async def cache_set(key: str, value) -> None:
    await get_redis().setex(key, settings.analytics_cache_ttl_seconds, json.dumps(value, default=str))


async def invalidate_channel_cache(channel_id: str) -> None:
    redis = get_redis()
    keys = [key async for key in redis.scan_iter(match=f"analytics:{channel_id}:*")]
    if keys:
        await redis.delete(*keys)
