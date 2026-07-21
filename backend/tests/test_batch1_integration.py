from __future__ import annotations

import os

import httpx
import pytest


@pytest.mark.asyncio
@pytest.mark.skipif(os.getenv("RUN_INTEGRATION_TESTS") != "1", reason="integration services required")
async def test_login_account_channel_and_rotating_session_flow():
    from main import create_app

    app = create_app(start_dependencies=True)
    async with app.router.lifespan_context(app):
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            login = await client.post("/api/v1/auth/login", json={
                "email": "demo@example.com", "password": "Demo123!",
            })
            assert login.status_code == 200, login.text
            access_token = login.json()["access_token"]
            old_refresh = client.cookies.get("smm_refresh")
            assert old_refresh
            headers = {"Authorization": f"Bearer {access_token}"}

            me = await client.get("/api/v1/auth/me", headers=headers)
            assert me.status_code == 200
            assert me.json()["email"] == "demo@example.com"

            accounts = await client.get("/api/v1/accounts", headers=headers)
            assert accounts.status_code == 200
            assert accounts.json()["total"] >= 1
            assert "access_token" not in accounts.text.lower()

            channels = await client.get("/api/v1/channels", headers=headers)
            assert channels.status_code == 200
            channel_id = channels.json()["items"][0]["id"]

            from src.config.security import create_access_token
            viewer_headers = {"Authorization": f"Bearer {create_access_token({'sub': me.json()['id'], 'role': 'viewer'})}"}
            viewer_read = await client.get("/api/v1/channels", headers=viewer_headers)
            viewer_write = await client.patch(
                f"/api/v1/channels/{channel_id}", headers=viewer_headers, json={"name": "forbidden"}
            )
            assert viewer_read.status_code == 200
            assert viewer_write.status_code == 403

            activated = await client.post(f"/api/v1/channels/{channel_id}/activate", headers=headers)
            assert activated.status_code == 200

            key = "batch1-integration-sync"
            first_job = await client.post(
                f"/api/v1/channels/{channel_id}/sync",
                headers={**headers, "Idempotency-Key": key},
                json={"resource": "videos"},
            )
            second_job = await client.post(
                f"/api/v1/channels/{channel_id}/sync",
                headers={**headers, "Idempotency-Key": key},
                json={"resource": "videos"},
            )
            assert first_job.status_code == second_job.status_code == 202
            assert first_job.json()["job_id"] == second_job.json()["job_id"]

            refreshed = await client.post("/api/v1/auth/refresh", json={})
            assert refreshed.status_code == 200
            assert client.cookies.get("smm_refresh") != old_refresh

        async with httpx.AsyncClient(transport=transport, base_url="http://test") as replay_client:
            replay_client.cookies.set("smm_refresh", old_refresh, path="/api/v1/auth")
            replay = await replay_client.post("/api/v1/auth/refresh", json={})
            assert replay.status_code == 401
