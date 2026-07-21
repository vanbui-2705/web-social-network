"""Observe and retry durable provider synchronization jobs."""
import uuid

from fastapi import APIRouter, Depends, HTTPException

from src.api.routes.channels import owned_channel, value
from src.config.database import get_db
from src.middleware.rbac import require_permission

router = APIRouter()


def serialize(job):
    return {"id": job.id, "account_id": job.accountId, "channel_id": job.channelId, "provider": value(job.provider),
            "resource": job.resource, "status": value(job.status), "attempts": job.attempts, "cursor": job.cursor,
            "error_code": job.errorCode, "error_message": job.errorMessage, "created_at": job.createdAt,
            "started_at": job.startedAt, "completed_at": job.completedAt}


async def _owned(job_id: str, user_id: str):
    job = await get_db().syncjob.find_unique(where={"id": job_id})
    if not job: raise HTTPException(404, "Job not found")
    if job.channelId: await owned_channel(job.channelId, user_id)
    elif not await get_db().account.find_first(where={"id": job.accountId, "userId": user_id}): raise HTTPException(404, "Job not found")
    return job


@router.get("/{job_id}")
async def get_job(job_id: str, user=Depends(require_permission("channels.read"))): return serialize(await _owned(job_id, user["sub"]))


@router.post("/{job_id}/retry", status_code=202)
async def retry_job(job_id: str, user=Depends(require_permission("sync.write"))):
    source = await _owned(job_id, user["sub"])
    if value(source.status) != "failed": raise HTTPException(409, "Only failed jobs can be retried")
    db = get_db(); job = await db.syncjob.create(data={"accountId": source.accountId, "channelId": source.channelId,
        "provider": value(source.provider), "resource": source.resource, "cursor": source.cursor, "idempotencyKey": f"retry:{source.id}:{uuid.uuid4()}"})
    if value(job.provider) == "tiktok":
        from src.workers.tasks import enqueue_tiktok_sync
        enqueue_tiktok_sync(job.id)
    else:
        from src.workers.tasks import enqueue_threads_sync
        enqueue_threads_sync(job.id)
    return serialize(job)
