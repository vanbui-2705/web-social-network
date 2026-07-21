from __future__ import annotations

import httpx
import pytest

from src.services.tiktok.display_client import TikTokDisplayClient


@pytest.mark.asyncio
async def test_display_client_retries_rate_limit(monkeypatch):
    calls = 0

    async def handler(request: httpx.Request):
        nonlocal calls
        calls += 1
        if calls == 1:
            return httpx.Response(429, json={"error": {"code": "rate_limit", "message": "slow down"}})
        return httpx.Response(200, json={"data": {"videos": [], "has_more": False}})

    async def no_sleep(_: float):
        return None

    monkeypatch.setattr("src.services.tiktok.display_client.asyncio.sleep", no_sleep)
    client = TikTokDisplayClient(base_url="https://tiktok.test", transport=httpx.MockTransport(handler))
    result = await client.list_videos("token")

    assert result["videos"] == []
    assert calls == 2
