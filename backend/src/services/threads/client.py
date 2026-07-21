"""Official Meta Threads API client."""
from __future__ import annotations

from typing import Any
from urllib.parse import urlencode

import httpx

from src.config.settings import settings


class ThreadsApiError(RuntimeError):
    pass


class ThreadsApiClient:
    def __init__(self, *, transport: httpx.AsyncBaseTransport | None = None):
        self.base_url = settings.threads_graph_api_url.rstrip("/")
        self.transport = transport

    def authorization_url(self, state: str) -> str:
        return f"{settings.threads_authorization_url}?{urlencode({'client_id': settings.threads_app_id, 'redirect_uri': settings.threads_redirect_uri, 'scope': 'threads_basic,threads_manage_insights,threads_read_replies,threads_manage_replies', 'response_type': 'code', 'state': state})}"

    async def exchange_code(self, code: str) -> dict[str, Any]:
        return await self._request("POST", "/oauth/access_token", data={
            "client_id": settings.threads_app_id, "client_secret": settings.threads_app_secret,
            "grant_type": "authorization_code", "redirect_uri": settings.threads_redirect_uri, "code": code,
        })

    async def exchange_long_lived_token(self, short_token: str) -> dict[str, Any]:
        return await self._request("GET", "/access_token", params={"grant_type": "th_exchange_token",
            "client_secret": settings.threads_app_secret, "access_token": short_token})

    async def refresh_long_lived_token(self, token: str) -> dict[str, Any]:
        return await self._request("GET", "/refresh_access_token", params={"grant_type": "th_refresh_token", "access_token": token})

    async def get_profile(self, token: str) -> dict[str, Any]:
        return await self._request("GET", "/me", token=token, params={"fields": "id,username,name,threads_profile_picture_url,threads_biography"})

    async def list_posts(self, token: str, after: str | None = None) -> dict[str, Any]:
        params = {"fields": "id,media_type,media_url,permalink,username,text,timestamp,thumbnail_url,is_quote_post", "limit": 50}
        if after: params["after"] = after
        return await self._request("GET", "/me/threads", token=token, params=params)

    async def get_insights(self, token: str, post_id: str) -> dict[str, Any]:
        return await self._request("GET", f"/{post_id}/insights", token=token, params={"metric": "views,likes,replies,reposts,quotes,shares"})

    async def list_replies(self, token: str, post_id: str) -> dict[str, Any]:
        return await self._request("GET", f"/{post_id}/replies", token=token, params={
            "fields": "id,text,username,timestamp,media_url,hide_status,has_replies,root_post,replied_to",
            "reverse": "false",
        })

    async def reply(self, token: str, post_id: str, text: str) -> dict[str, Any]:
        container = await self._request("POST", "/me/threads", token=token, params={
            "media_type": "TEXT", "text": text, "reply_to_id": post_id,
        })
        return await self._request("POST", f"/{container['id']}/threads_publish", token=token)

    async def delete_post(self, token: str, platform_id: str) -> dict[str, Any]:
        return await self._request("DELETE", f"/{platform_id}", token=token)

    async def _request(self, method: str, path: str, *, token: str | None = None, params=None, data=None):
        headers = {"Authorization": f"Bearer {token}"} if token else {}
        async with httpx.AsyncClient(timeout=settings.tiktok_request_timeout_seconds, transport=self.transport) as client:
            response = await client.request(method, f"{self.base_url}{path}", headers=headers, params=params, data=data)
        try: payload = response.json()
        except ValueError as exc: raise ThreadsApiError("Threads returned non-JSON response") from exc
        if response.is_error or payload.get("error"):
            error = payload.get("error") or {}
            raise ThreadsApiError(error.get("message") or "Threads API request failed")
        return payload
