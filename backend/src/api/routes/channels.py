"""Owned channel queries and sync commands."""
from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, Header, HTTPException

from src.config.database import get_db
from src.config.redis_client import get_redis
from src.middleware.rbac import require_permission
from src.schemas.channel import ChannelUpdate, SyncRequest
from src.services.access_control import accessible_account_ids

router = APIRouter()


def value(item):
    return item.value if hasattr(item, "value") else str(item)


def serialize(channel):
    return {
        "id": channel.id, "account_id": channel.accountId,
        "name": channel.name, "platform": value(channel.platform), "handle": channel.handle,
        "follower_count": channel.followerCount, "verified": channel.verified,
        "status": value(channel.status), "timezone": channel.timezone,
        "last_synced_at": channel.lastSyncedAt, "sync_error": channel.syncError,
    }


async def owned_channel(channel_id: str, user_id: str):
    db = get_db(); account_ids = await accessible_account_ids(user_id)
    channel = await db.channel.find_first(where={"id": channel_id, "accountId": {"in": account_ids}, "deletedAt": None})
    if not channel:
        raise HTTPException(404, "Channel not found")
    return channel


@router.get("")
async def list_channels(user=Depends(require_permission("channels.read"))):
    db = get_db(); account_ids = await accessible_account_ids(user["sub"])
    items = await db.channel.find_many(where={"accountId": {"in": account_ids}, "deletedAt": None}, order={"createdAt": "asc"})
    return {"items": [serialize(item) for item in items], "total": len(items)}


@router.get("/{channel_id}")
async def get_channel(channel_id: str, user=Depends(require_permission("channels.read"))):
    return serialize(await owned_channel(channel_id, user["sub"]))


@router.patch("/{channel_id}")
async def update_channel(channel_id: str, body: ChannelUpdate, user=Depends(require_permission("channels.write"))):
    channel = await owned_channel(channel_id, user["sub"])
    data = {key: val for key, val in body.model_dump().items() if val is not None}
    if data:
        channel = await get_db().channel.update(where={"id": channel.id}, data=data)
    return serialize(channel)


@router.post("/{channel_id}/activate")
async def activate_channel(channel_id: str, user=Depends(require_permission("channels.read"))):
    channel = await owned_channel(channel_id, user["sub"])
    if value(channel.status) != "active":
        raise HTTPException(409, "Channel is not active")
    await get_redis().set(f"active_channel:{user['sub']}", channel.id)
    return {"active_channel_id": channel.id}


@router.post("/{channel_id}/sync", status_code=202)
async def enqueue_sync(
    channel_id: str,
    body: SyncRequest,
    user=Depends(require_permission("sync.write")),
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
):
    channel = await owned_channel(channel_id, user["sub"])
    if value(channel.status) != "active":
        raise HTTPException(409, "Channel is not active")
    key = idempotency_key or str(uuid.uuid4())
    db = get_db()
    existing = await db.syncjob.find_unique(where={"idempotencyKey": key})
    created = False
    if existing:
        if existing.channelId != channel.id:
            raise HTTPException(409, "Idempotency key is already used")
        job = existing
    else:
        job = await db.syncjob.create(data={
            "accountId": channel.accountId, "channelId": channel.id,
            "provider": value(channel.platform), "resource": body.resource,
            "idempotencyKey": key,
        })
        created = True
    if created and value(channel.platform) == "tiktok":
        from src.workers.tasks import enqueue_tiktok_sync

        enqueue_tiktok_sync(job.id)
    if created and value(channel.platform) == "threads":
        from src.workers.tasks import enqueue_threads_sync

        enqueue_threads_sync(job.id)
    return {"job_id": job.id, "status": value(job.status), "resource": job.resource}


@router.get("/{channel_id}/sync-status")
async def sync_status(channel_id: str, user=Depends(require_permission("channels.read"))):
    channel = await owned_channel(channel_id, user["sub"])
    jobs = await get_db().syncjob.find_many(where={"channelId": channel.id}, order={"createdAt": "desc"}, take=10)
    return {"last_synced_at": channel.lastSyncedAt, "sync_error": channel.syncError, "jobs": [{
        "id": job.id, "resource": job.resource, "status": value(job.status),
        "attempts": job.attempts, "error_code": job.errorCode, "created_at": job.createdAt,
    } for job in jobs]}
