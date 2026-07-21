"""Normalize Threads posts and insights into PostgreSQL."""
from __future__ import annotations

from datetime import datetime, timezone

from prisma import Json

from src.config.credentials import decrypt_credential
from src.config.database import get_db
from src.services.cache_service import invalidate_channel_cache
from src.services.threads.client import ThreadsApiClient, ThreadsApiError


def metric_values(payload):
    values = {}
    for item in payload.get("data", []):
        raw = item.get("values", [{}])[0].get("value", 0)
        values[item.get("name")] = raw if isinstance(raw, (int, float)) else 0
    return values


async def process_threads_sync_job(job_id: str, client=None):
    db = get_db(); job = await db.syncjob.find_unique(where={"id": job_id})
    if not job: raise ValueError("Sync job not found")
    account = await db.account.find_unique(where={"id": job.accountId}); channel = await db.channel.find_unique(where={"id": job.channelId})
    if not account or not channel: raise ValueError("Sync account or channel unavailable")
    await db.syncjob.update(where={"id": job.id}, data={"status":"running","startedAt":datetime.now(timezone.utc),"attempts":{"increment":1}})
    reader = client or ThreadsApiClient(); count = 0
    try:
        token = decrypt_credential(account.accessToken)
        if not token:
            raise ValueError("Threads access token is missing")
        after = job.cursor
        for _ in range(10):
            payload = await reader.list_posts(token, after=after)
            for raw in payload.get("data", []):
                post_id = str(raw["id"]); created = datetime.fromisoformat(raw["timestamp"].replace("Z", "+00:00"))
                post = await db.threadpost.upsert(where={"accountId_platformId":{"accountId":account.id,"platformId":post_id}}, data={
                    "create":{"channelId":channel.id,"accountId":account.id,"platformId":post_id,"text":raw.get("text"),"mediaUrls":[url for url in [raw.get("media_url"),raw.get("thumbnail_url")] if url],"createdAt":created},
                    "update":{"text":raw.get("text"),"mediaUrls":[url for url in [raw.get("media_url"),raw.get("thumbnail_url")] if url],"isRemoved":False},
                })
                insights = metric_values(await reader.get_insights(token, post_id))
                metric = lambda name: int(insights[name]) if name in insights else None
                await db.threadstats.create(data={"postId":post.id,"accountId":account.id,"likeCount":metric("likes"),"replyCount":metric("replies"),"repostCount":metric("reposts"),"views":metric("views"),"quoteCount":metric("quotes"),"shareCount":metric("shares")})
                await db.providerpayload.create(data={"provider":"threads","resource":"post","externalId":post_id,"accountId":account.id,"channelId":channel.id,"payload":Json(raw)})
                try:
                    replies = await reader.list_replies(token, post_id)
                except ThreadsApiError:
                    replies = {"data": []}
                for reply in replies.get("data", []):
                    reply_id = str(reply["id"])
                    reply_created = datetime.fromisoformat(reply["timestamp"].replace("Z", "+00:00"))
                    existing = await db.comment.find_first(where={"accountId": account.id, "platformId": reply_id})
                    if existing:
                        await db.comment.update(where={"id": existing.id}, data={"text": reply.get("text") or "", "isHidden": reply.get("hide_status") == "HIDDEN"})
                    else:
                        await db.comment.create(data={"accountId": account.id, "channelId": channel.id, "postId": post.id,
                            "platformId": reply_id, "platform": "threads", "text": reply.get("text") or "",
                            "authorUsername": reply.get("username") or "unknown", "createdAt": reply_created,
                            "isHidden": reply.get("hide_status") == "HIDDEN"})
                count += 1
            paging = payload.get("paging", {}); after = paging.get("cursors",{}).get("after")
            await db.syncjob.update(where={"id":job.id},data={"cursor":after})
            if not paging.get("next") or not after: break
        completed=datetime.now(timezone.utc)
        await db.syncjob.update(where={"id":job.id},data={"status":"done","completedAt":completed,"errorCode":None,"errorMessage":None})
        await db.channel.update(where={"id":channel.id},data={"lastSyncedAt":completed,"syncError":None})
        await db.account.update(where={"id":account.id},data={"lastSyncedAt":completed})
        await invalidate_channel_cache(channel.id)
        return {"posts":count}
    except Exception as exc:
        await db.syncjob.update(where={"id":job.id},data={"status":"failed","completedAt":datetime.now(timezone.utc),"errorCode":"provider_sync_failed","errorMessage":str(exc)[:1000]})
        await db.channel.update(where={"id":channel.id},data={"syncError":str(exc)[:1000]})
        raise
