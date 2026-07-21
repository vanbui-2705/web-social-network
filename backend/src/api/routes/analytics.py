"""Dashboard analytics derived from stored stat snapshots."""
from collections import defaultdict
from datetime import datetime

from fastapi import APIRouter, Depends, Query

from src.api.routes.videos import resolve_channel, stats_data, video_data
from src.config.database import get_db
from src.middleware.rbac import require_permission
from src.services.cache_service import cache_get, cache_set

router = APIRouter()


async def latest_stats(channel_id: str):
    db = get_db()
    videos = await db.video.find_many(where={"channelId": channel_id, "isRemoved": False})
    result = []
    for video in videos:
        stat = await db.videostats.find_first(where={"videoId": video.id}, order={"fetchedAt": "desc"})
        if stat:
            result.append((video, stat))
    return result


@router.get("/overview")
async def overview(channel_id: str | None = None, user=Depends(require_permission("analytics.read"))):
    channel = await resolve_channel(user["sub"], channel_id)
    cache_key = f"analytics:{channel.id}:overview"
    cached = await cache_get(cache_key)
    if cached is not None:
        return cached
    pairs = await latest_stats(channel.id)
    totals = {key: sum(getattr(stat, field) for _, stat in pairs) for key, field in {
        "views": "views", "likes": "likes", "comments": "commentsCount", "shares": "shares", "saves": "bookmarks"
    }.items()}
    totals["followers"] = channel.followerCount
    totals["videos"] = len(pairs)
    totals["engagement_rate"] = ((totals["likes"] + totals["comments"] + totals["shares"]) / totals["views"] * 100) if totals["views"] else 0
    await cache_set(cache_key, totals)
    return totals


@router.get("/timeseries")
async def timeseries(
    channel_id: str | None = None, start_at: datetime | None = None, end_at: datetime | None = None,
    user=Depends(require_permission("analytics.read")),
):
    channel = await resolve_channel(user["sub"], channel_id)
    cache_key = f"analytics:{channel.id}:timeseries:{start_at}:{end_at}"
    cached = await cache_get(cache_key)
    if cached is not None:
        return cached
    videos = await get_db().video.find_many(where={"channelId": channel.id})
    ids = [video.id for video in videos]
    where = {"videoId": {"in": ids}}
    date_filter = {}
    if start_at: date_filter["gte"] = start_at
    if end_at: date_filter["lte"] = end_at
    if date_filter: where["fetchedAt"] = date_filter
    stats = await get_db().videostats.find_many(where=where, order={"fetchedAt": "asc"}) if ids else []
    buckets = defaultdict(lambda: {"views": 0, "likes": 0, "comments": 0, "shares": 0})
    for stat in stats:
        bucket = buckets[stat.fetchedAt.date().isoformat()]
        bucket["views"] += stat.views; bucket["likes"] += stat.likes
        bucket["comments"] += stat.commentsCount; bucket["shares"] += stat.shares
    result = {"items": [{"date": date, **values} for date, values in sorted(buckets.items())]}
    await cache_set(cache_key, result)
    return result


@router.get("/top-content")
async def top_content(
    channel_id: str | None = None, limit: int = Query(5, ge=1, le=20),
    user=Depends(require_permission("analytics.read")),
):
    channel = await resolve_channel(user["sub"], channel_id)
    pairs = await latest_stats(channel.id)
    pairs.sort(key=lambda pair: pair[1].views, reverse=True)
    return {"items": [await video_data(video) for video, _ in pairs[:limit]]}
