from __future__ import annotations

import os
import uuid

import httpx
import pytest


class FakeTikTokReader:
    async def get_user_info(self, access_token: str):
        assert access_token == "development-only-not-a-real-token"
        return {"follower_count": 321, "is_verified": True}

    async def list_videos(self, access_token: str, *, cursor=None, max_count=20):
        return {"videos": [{
            "id": "integration-video-1", "create_time": 1710000000,
            "video_description": "Real database integration #pytest",
            "cover_image_url": "https://example.test/cover.jpg",
            "share_url": "https://example.test/video",
            "view_count": 1000, "like_count": 100, "comment_count": 20, "share_count": 10,
        }], "has_more": False, "cursor": None}


@pytest.mark.asyncio
@pytest.mark.skipif(os.getenv("RUN_INTEGRATION_TESTS") != "1", reason="integration services required")
async def test_tiktok_sync_to_video_and_analytics_api():
    from main import create_app
    from src.config.database import get_db
    from src.config.security import create_access_token
    from src.services.tiktok.sync_service import process_sync_job

    app = create_app(start_dependencies=True)
    async with app.router.lifespan_context(app):
        db = get_db()
        user = await db.user.find_unique(where={"email": "demo@example.com"})
        account = await db.account.find_first(where={"userId": user.id, "isActive": True})
        channel = await db.channel.find_first(where={"accountId": account.id})
        job = await db.syncjob.create(data={
            "accountId": account.id, "channelId": channel.id, "provider": "tiktok",
            "resource": "all", "idempotencyKey": f"batch2-{uuid.uuid4()}",
        })

        result = await process_sync_job(job.id, FakeTikTokReader())
        assert result == {"videos": 1}
        completed = await db.syncjob.find_unique(where={"id": job.id})
        assert getattr(completed.status, "value", completed.status) == "done"

        token = create_access_token({"sub": user.id, "role": "admin", "account_id": account.id})
        headers = {"Authorization": f"Bearer {token}"}
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            videos = await client.get(f"/api/v1/videos?channel_id={channel.id}", headers=headers)
            overview = await client.get(f"/api/v1/analytics/overview?channel_id={channel.id}", headers=headers)
            series = await client.get(f"/api/v1/analytics/timeseries?channel_id={channel.id}", headers=headers)
            top = await client.get(f"/api/v1/analytics/top-content?channel_id={channel.id}", headers=headers)

        assert videos.status_code == overview.status_code == series.status_code == top.status_code == 200
        synced = next(item for item in videos.json()["items"] if item["platform_id"] == "integration-video-1")
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            detail = await client.get(f"/api/v1/videos/{synced['id']}", headers=headers)
            insights = await client.get(f"/api/v1/videos/{synced['id']}/insights", headers=headers)
        assert detail.status_code == insights.status_code == 200
        assert synced["stats"]["views"] == 1000
        assert insights.json()["stats_history"]
        assert overview.json()["views"] >= 1000
        assert series.json()["items"]
        assert top.json()["items"]

        from src.config.redis_client import get_redis
        assert await get_redis().exists(f"analytics:{channel.id}:overview")
