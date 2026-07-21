"""TikTok videos backed by normalized PostgreSQL data."""
from fastapi import APIRouter, Depends, HTTPException, Query

from src.config.database import get_db
from src.config.redis_client import get_redis
from src.middleware.rbac import require_permission
from src.services.access_control import accessible_account_ids

router = APIRouter()


async def resolve_channel(user_id: str, channel_id: str | None):
    channel_id = channel_id or await get_redis().get(f"active_channel:{user_id}")
    if not channel_id:
        raise HTTPException(422, "channel_id is required when no active channel is selected")
    db = get_db(); account_ids = await accessible_account_ids(user_id)
    channel = await db.channel.find_first(where={"id": channel_id, "accountId": {"in": account_ids}, "deletedAt": None})
    if not channel:
        raise HTTPException(404, "Channel not found")
    return channel


def stats_data(stats):
    if not stats:
        return None
    return {"views": stats.views, "likes": stats.likes, "comments": stats.commentsCount,
            "shares": stats.shares, "bookmarks": stats.bookmarks,
            "engagement_rate": stats.engagementRate, "fetched_at": stats.fetchedAt}


async def video_data(video):
    stats = await get_db().videostats.find_first(where={"videoId": video.id}, order={"fetchedAt": "desc"})
    return {"id": video.id, "channel_id": video.channelId, "platform_id": video.platformId,
            "description": video.description, "cover_url": video.coverUrl, "video_url": video.videoUrl,
            "hashtags": video.hashtags, "published_at": video.publishedAt, "stats": stats_data(stats)}


@router.get("")
async def list_videos(
    channel_id: str | None = None, search: str | None = None,
    page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100),
    user=Depends(require_permission("videos.read")),
):
    channel = await resolve_channel(user["sub"], channel_id)
    where = {"channelId": channel.id, "isRemoved": False}
    if search:
        where["description"] = {"contains": search, "mode": "insensitive"}
    db = get_db()
    total = await db.video.count(where=where)
    videos = await db.video.find_many(where=where, order={"publishedAt": "desc"}, skip=(page - 1) * page_size, take=page_size)
    return {"items": [await video_data(video) for video in videos], "page": page, "page_size": page_size, "total": total}


@router.get("/{video_id}/insights")
async def video_insights(video_id: str, user=Depends(require_permission("videos.read"))):
    video = await get_db().video.find_unique(where={"id": video_id})
    if not video:
        raise HTTPException(404, "Video not found")
    await resolve_channel(user["sub"], video.channelId)
    db = get_db()
    stats = await db.videostats.find_many(where={"videoId": video.id}, order={"fetchedAt": "asc"})
    audiences = await db.videoaudience.find_many(where={"videoId": video.id})
    traffic = await db.videotrafficsource.find_many(where={"videoId": video.id})
    retention = await db.videoretention.find_many(where={"videoId": video.id}, order={"second": "asc"})
    keywords = await db.videokeyword.find_many(where={"videoId": video.id}, order={"score": "desc"})
    return {"stats_history": [stats_data(item) for item in stats],
            "audience": [{"region": x.region, "gender": x.gender, "age_group": x.ageGroup, "percentage": x.percentage} for x in audiences],
            "traffic": [{"source": x.source, "percentage": x.percentage} for x in traffic],
            "retention": [{"second": x.second, "percentage": x.percentage} for x in retention],
            "keywords": [{"keyword": x.keyword, "score": x.score} for x in keywords]}


@router.get("/{video_id}")
async def get_video(video_id: str, user=Depends(require_permission("videos.read"))):
    video = await get_db().video.find_unique(where={"id": video_id})
    if not video:
        raise HTTPException(404, "Video not found")
    await resolve_channel(user["sub"], video.channelId)
    return await video_data(video)
