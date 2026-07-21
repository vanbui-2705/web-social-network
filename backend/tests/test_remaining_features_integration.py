from __future__ import annotations

import os
import uuid
from datetime import datetime, timezone

import httpx
import pytest


class FakeThreadsReader:
    async def list_posts(self, token, after=None):
        assert token == "threads-test-token"
        return {"data": [{"id": "post-integration", "text": "Threads integration", "timestamp": "2026-07-20T08:00:00Z"}], "paging": {}}

    async def get_insights(self, token, post_id):
        return {"data": [{"name": "views", "values": [{"value": 99}]}, {"name": "likes", "values": [{"value": 7}]}]}

    async def list_replies(self, token, post_id):
        return {"data": [{"id": "reply-integration", "text": "Useful post", "username": "reader", "timestamp": "2026-07-20T08:10:00Z"}]}


@pytest.mark.asyncio
@pytest.mark.skipif(os.getenv("RUN_INTEGRATION_TESTS") != "1", reason="integration services required")
async def test_threads_comments_inbox_followers_and_report(tmp_path, monkeypatch):
    from main import create_app
    from src.config.credentials import encrypt_credential
    from src.config.database import get_db
    from src.config.security import create_access_token
    from src.config.settings import settings
    from src.services.report_service import process_report_job
    from src.services.threads.sync_service import process_threads_sync_job

    app = create_app(start_dependencies=True)
    async with app.router.lifespan_context(app):
        db = get_db(); user = await db.user.find_unique(where={"email": "demo@example.com"}); suffix = uuid.uuid4().hex
        account = await db.account.create(data={"userId": user.id, "platform": "threads", "platformUid": suffix,
            "username": f"threads_{suffix[:8]}", "accessToken": encrypt_credential("threads-test-token"), "integrationType": "official"})
        channel = await db.channel.create(data={"userId": user.id, "accountId": account.id, "name": "Threads test", "platform": "threads", "handle": suffix})
        job = await db.syncjob.create(data={"accountId": account.id, "channelId": channel.id, "provider": "threads", "resource": "posts", "idempotencyKey": suffix})
        assert await process_threads_sync_job(job.id, FakeThreadsReader()) == {"posts": 1}
        await db.followersnapshot.create(data={"channelId": channel.id, "accountId": account.id, "followerCount": 10, "followerDelta": 2})
        conversation = await db.conversation.create(data={"accountId": account.id, "channelId": channel.id, "platform": "threads",
            "platformId": suffix, "participantUid": "customer", "participantName": "Customer", "lastMessageAt": datetime.now(timezone.utc), "unreadCount": 1})
        await db.message.create(data={"accountId": account.id, "channelId": channel.id, "platform": "threads", "conversationId": conversation.id,
            "messageId": suffix, "direction": "inbound", "text": "Hello", "attachments": [], "createdAt": datetime.now(timezone.utc)})
        token = create_access_token({"sub": user.id, "role": "admin", "account_id": account.id}); headers = {"Authorization": f"Bearer {token}"}
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            threads = await client.get("/api/v1/threads", params={"channel_id": channel.id}, headers=headers)
            comments = await client.get("/api/v1/comments", params={"channel_id": channel.id}, headers=headers)
            inbox = await client.get("/api/v1/messages/conversations", params={"channel_id": channel.id}, headers=headers)
            marked = await client.post(f"/api/v1/messages/conversations/{conversation.id}/read", headers=headers)
            followers = await client.get("/api/v1/followers/summary", params={"channel_id": channel.id}, headers=headers)
            unsupported = await client.post(f"/api/v1/messages/conversations/{conversation.id}/messages", json={"text": "reply"}, headers=headers)
        assert threads.status_code == comments.status_code == inbox.status_code == marked.status_code == followers.status_code == 200
        assert threads.json()["items"][0]["stats"]["views"] == 99
        assert comments.json()["items"][0]["author_username"] == "reader"
        assert inbox.json()["items"][0]["unread_count"] == 1 and unsupported.status_code == 501
        monkeypatch.setattr(settings, "report_storage_path", str(tmp_path))
        report = await db.reportjob.create(data={"userId": user.id, "accountId": account.id, "type": "thread", "filters": "{}", "format": "csv"})
        result = await process_report_job(report.id)
        assert result["rows"] == 1 and (tmp_path / f"{report.id}.csv").is_file()
        for format_name in ("xlsx", "pdf"):
            extra = await db.reportjob.create(data={"userId": user.id, "accountId": account.id, "type": "thread", "filters": "{}", "format": format_name})
            generated = await process_report_job(extra.id)
            assert generated["rows"] == 1 and (tmp_path / f"{extra.id}.{format_name}").stat().st_size > 0

        delegated = await db.user.create(data={"email": f"staff-{suffix}@example.com", "fullName": "Scoped Staff", "passwordHash": "unused"})
        delegated_staff = await db.staff.create(data={"userId": delegated.id, "role": "manager", "assignedAccounts": "[]", "createdBy": user.id})
        delegated_token = create_access_token({"sub": delegated.id, "role": "manager", "account_id": None})
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            delegated_channels = await client.get("/api/v1/channels", headers={"Authorization": f"Bearer {delegated_token}"})
            self_demote = await client.patch(f"/api/v1/staff/{delegated_staff.id}", json={"role": "viewer"}, headers={"Authorization": f"Bearer {delegated_token}"})
        assert delegated_channels.status_code == 200
        assert any(item["id"] == channel.id for item in delegated_channels.json()["items"])
        assert self_demote.status_code == 403
