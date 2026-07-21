"""Follower directory and historical snapshot analytics."""
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, Query

from src.api.routes.videos import resolve_channel
from src.config.database import get_db
from src.middleware.rbac import require_permission

router = APIRouter()


@router.get("")
async def list_followers(channel_id: str | None = None, active: bool = True, search: str | None = None,
                         page: int = Query(1, ge=1), page_size: int = Query(50, ge=1, le=100),
                         user=Depends(require_permission("followers.read"))):
    channel = await resolve_channel(user["sub"], channel_id); where = {"channelId": channel.id, "isFollower": active}
    if search: where["username"] = {"contains": search, "mode": "insensitive"}
    db = get_db(); total = await db.follower.count(where=where)
    rows = await db.follower.find_many(where=where, order={"followedAt": "desc"}, skip=(page-1)*page_size, take=page_size)
    return {"items": [{"id": x.id, "platform_uid": x.platformUid, "username": x.username, "display_name": x.displayName,
                       "avatar_url": x.avatarUrl, "is_follower": x.isFollower, "followed_at": x.followedAt} for x in rows],
            "page": page, "page_size": page_size, "total": total,
            "capability": {"list_available": False, "note": "Current official integrations expose aggregate follower counts only"}}


@router.get("/summary")
async def summary(channel_id: str | None = None, days: int = Query(30, ge=1, le=365),
                  user=Depends(require_permission("followers.read"))):
    channel = await resolve_channel(user["sub"], channel_id); db = get_db()
    since = datetime.now(timezone.utc) - timedelta(days=days)
    snapshots = await db.followersnapshot.find_many(where={"channelId": channel.id, "snapshotAt": {"gte": since}}, order={"snapshotAt": "asc"})
    current = snapshots[-1].followerCount if snapshots else (channel.followerCount or 0)
    start = snapshots[0].followerCount if snapshots else current
    return {"total": current, "net_change": current-start, "period_days": days,
            "new_known_profiles": await db.follower.count(where={"channelId": channel.id, "isFollower": True, "followedAt": {"gte": since}})}


@router.get("/timeseries")
async def timeseries(channel_id: str | None = None, days: int = Query(90, ge=1, le=730),
                     user=Depends(require_permission("followers.read"))):
    channel = await resolve_channel(user["sub"], channel_id); since = datetime.now(timezone.utc)-timedelta(days=days)
    rows = await get_db().followersnapshot.find_many(where={"channelId": channel.id, "snapshotAt": {"gte": since}}, order={"snapshotAt": "asc"})
    return {"items": [{"at": x.snapshotAt, "count": x.followerCount, "delta": x.followerDelta} for x in rows]}
