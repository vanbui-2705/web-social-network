"""TikTok Display API synchronization into normalized PostgreSQL models."""
from __future__ import annotations

import re
from datetime import datetime, timezone
from typing import Any, Protocol

from prisma import Json

from src.config.credentials import decrypt_credential
from src.config.database import get_db
from src.services.tiktok.display_client import TikTokDisplayClient
from src.services.cache_service import invalidate_channel_cache


class TikTokReader(Protocol):
    async def get_user_info(self, access_token: str) -> dict[str, Any]: ...
    async def list_videos(self, access_token: str, *, cursor: int | None = None, max_count: int = 20) -> dict[str, Any]: ...


def _published_at(value: Any):
    if value is None:
        return None
    return datetime.fromtimestamp(int(value), tz=timezone.utc)


async def process_sync_job(job_id: str, client: TikTokReader | None = None) -> dict[str, int]:
    db = get_db()
    job = await db.syncjob.find_unique(where={"id": job_id})
    if not job:
        raise ValueError("Sync job not found")
    if str(getattr(job.status, "value", job.status)) == "done":
        return {"videos": 0}
    account = await db.account.find_unique(where={"id": job.accountId})
    channel = await db.channel.find_unique(where={"id": job.channelId}) if job.channelId else None
    if not account or not channel or not account.isActive:
        raise ValueError("Sync account or channel is unavailable")

    await db.syncjob.update(where={"id": job.id}, data={"status": "running", "startedAt": datetime.now(timezone.utc), "attempts": {"increment": 1}})
    reader = client or TikTokDisplayClient()
    count = 0
    try:
        token = decrypt_credential(account.accessToken)
        if not token:
            raise ValueError("Provider access token is missing")
        if job.resource in ("profile", "all"):
            profile = await reader.get_user_info(token)
            await db.channel.update(where={"id": channel.id}, data={
                "followerCount": profile.get("follower_count"),
                "verified": bool(profile.get("is_verified", False)),
                "syncError": None,
            })
        if job.resource in ("videos", "all"):
            cursor = int(job.cursor) if job.cursor else None
            for _ in range(10):
                payload = await reader.list_videos(token, cursor=cursor, max_count=20)
                videos = payload.get("videos", [])
                fetched_at = datetime.now(timezone.utc)
                for raw in videos:
                    platform_id = str(raw["id"])
                    video = await db.video.upsert(
                        where={"accountId_platformId": {"accountId": account.id, "platformId": platform_id}},
                        data={
                            "create": {
                                "channelId": channel.id, "accountId": account.id, "platform": "tiktok",
                                "platformId": platform_id, "description": raw.get("video_description") or raw.get("title"),
                                "coverUrl": raw.get("cover_image_url"), "videoUrl": raw.get("share_url"),
                                "hashtags": re.findall(r"#([\w-]+)", raw.get("video_description") or ""),
                                "publishedAt": _published_at(raw.get("create_time")),
                            },
                            "update": {
                                "description": raw.get("video_description") or raw.get("title"),
                                "coverUrl": raw.get("cover_image_url"), "videoUrl": raw.get("share_url"),
                                "hashtags": re.findall(r"#([\w-]+)", raw.get("video_description") or ""),
                                "publishedAt": _published_at(raw.get("create_time")), "isRemoved": False,
                            },
                        },
                    )
                    views = int(raw.get("view_count") or 0)
                    likes = int(raw.get("like_count") or 0)
                    comments = int(raw.get("comment_count") or 0)
                    shares = int(raw.get("share_count") or 0)
                    await db.videostats.create(data={
                        "videoId": video.id, "accountId": account.id, "views": views, "likes": likes,
                        "commentsCount": comments, "shares": shares,
                        "engagementRate": ((likes + comments + shares) / views * 100) if views else 0,
                        "fetchedAt": fetched_at,
                    })
                    await db.providerpayload.create(data={
                        "provider": "tiktok", "resource": "video", "externalId": platform_id,
                        "accountId": account.id, "channelId": channel.id, "payload": Json(raw),
                    })
                    count += 1
                cursor = payload.get("cursor")
                await db.syncjob.update(where={"id": job.id}, data={"cursor": str(cursor) if cursor is not None else None})
                if not payload.get("has_more") or cursor is None:
                    break
        completed = datetime.now(timezone.utc)
        await db.syncjob.update(where={"id": job.id}, data={"status": "done", "completedAt": completed, "errorCode": None, "errorMessage": None})
        await db.channel.update(where={"id": channel.id}, data={"lastSyncedAt": completed, "syncError": None})
        await db.account.update(where={"id": account.id}, data={"lastSyncedAt": completed})
        await invalidate_channel_cache(channel.id)
        return {"videos": count}
    except Exception as exc:
        await db.syncjob.update(where={"id": job.id}, data={"status": "failed", "completedAt": datetime.now(timezone.utc), "errorCode": "provider_sync_failed", "errorMessage": str(exc)[:1000]})
        await db.channel.update(where={"id": channel.id}, data={"syncError": str(exc)[:1000]})
        raise
