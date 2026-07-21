import asyncio

from src.services.tiktok.sync_service import process_sync_job
from src.services.tiktok.token_service import refresh_expiring_tiktok_accounts
from src.services.sync_scheduler import schedule_active_threads_channels, schedule_active_tiktok_channels
from src.services.threads.sync_service import process_threads_sync_job
from src.services.threads.token_service import refresh_expiring_threads_accounts
from src.services.report_service import process_report_job
from src.workers.celery_app import celery_app


@celery_app.task(name="sync.tiktok", autoretry_for=(Exception,), retry_backoff=True, max_retries=3)
def sync_tiktok(job_id: str):
    return asyncio.run(process_sync_job(job_id))


def enqueue_tiktok_sync(job_id: str) -> None:
    celery_app.send_task("sync.tiktok", args=[job_id])


@celery_app.task(name="sync.threads", autoretry_for=(Exception,), retry_backoff=True, max_retries=3)
def sync_threads(job_id: str):
    return asyncio.run(process_threads_sync_job(job_id))


def enqueue_threads_sync(job_id: str) -> None:
    celery_app.send_task("sync.threads", args=[job_id])


@celery_app.task(name="auth.refresh_tiktok_tokens")
def refresh_tiktok_tokens():
    return asyncio.run(refresh_expiring_tiktok_accounts())


@celery_app.task(name="auth.refresh_threads_tokens")
def refresh_threads_tokens():
    return asyncio.run(refresh_expiring_threads_accounts())


@celery_app.task(name="sync.schedule_tiktok")
def schedule_tiktok():
    return asyncio.run(schedule_active_tiktok_channels())


@celery_app.task(name="sync.schedule_threads")
def schedule_threads():
    return asyncio.run(schedule_active_threads_channels())


@celery_app.task(name="reports.generate", autoretry_for=(Exception,), retry_backoff=True, max_retries=2)
def generate_report(job_id: str):
    return asyncio.run(process_report_job(job_id))


def enqueue_report(job_id: str) -> None:
    celery_app.send_task("reports.generate", args=[job_id])
