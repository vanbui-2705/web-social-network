"""Create durable scheduled sync jobs without duplicating a time bucket."""
from __future__ import annotations

from datetime import datetime, timezone

from src.config.database import get_db
from src.config.settings import settings


async def schedule_active_tiktok_channels(resource: str = "all") -> dict[str, int]:
    db = get_db()
    channels = await db.channel.find_many(where={"platform": "tiktok", "status": "active", "deletedAt": None})
    bucket = int(datetime.now(timezone.utc).timestamp()) // (settings.scheduled_sync_minutes * 60)
    created = 0
    from src.workers.tasks import enqueue_tiktok_sync
    for channel in channels:
        account = await db.account.find_unique(where={"id": channel.accountId})
        if not account or not account.isActive:
            continue
        key = f"scheduled:{channel.id}:{resource}:{bucket}"
        if await db.syncjob.find_unique(where={"idempotencyKey": key}):
            continue
        job = await db.syncjob.create(data={
            "accountId": account.id, "channelId": channel.id, "provider": "tiktok",
            "resource": resource, "idempotencyKey": key,
        })
        enqueue_tiktok_sync(job.id)
        created += 1
    return {"created": created}


async def schedule_active_threads_channels(resource: str = "posts") -> dict[str, int]:
    db = get_db()
    channels = await db.channel.find_many(where={"platform": "threads", "status": "active", "deletedAt": None})
    bucket = int(datetime.now(timezone.utc).timestamp()) // (settings.scheduled_sync_minutes * 60)
    created = 0
    from src.workers.tasks import enqueue_threads_sync
    for channel in channels:
        account = await db.account.find_unique(where={"id": channel.accountId})
        if not account or not account.isActive:
            continue
        key = f"scheduled:{channel.id}:{resource}:{bucket}"
        if await db.syncjob.find_unique(where={"idempotencyKey": key}):
            continue
        job = await db.syncjob.create(data={
            "accountId": account.id, "channelId": channel.id, "provider": "threads",
            "resource": resource, "idempotencyKey": key,
        })
        enqueue_threads_sync(job.id)
        created += 1
    return {"created": created}
