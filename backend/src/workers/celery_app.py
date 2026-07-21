from celery import Celery

from src.config.settings import settings

celery_app = Celery("smm", broker=settings.redis_url, backend=settings.redis_url)
celery_app.conf.update(
    task_track_started=True,
    task_time_limit=300,
    timezone="UTC",
    beat_schedule={
        "refresh-provider-tokens": {"task": "auth.refresh_tiktok_tokens", "schedule": 3600.0},
        "refresh-threads-tokens": {"task": "auth.refresh_threads_tokens", "schedule": 3600.0},
        "sync-active-tiktok-channels": {"task": "sync.schedule_tiktok", "schedule": settings.scheduled_sync_minutes * 60.0},
        "sync-active-threads-channels": {"task": "sync.schedule_threads", "schedule": settings.scheduled_sync_minutes * 60.0},
    },
)
celery_app.autodiscover_tasks(["src.workers"])
