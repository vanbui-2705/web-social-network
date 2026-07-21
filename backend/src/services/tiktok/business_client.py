from __future__ import annotations

from typing import Any

import httpx

from src.config.settings import settings
from src.services.tiktok.errors import TikTokApiError


class TikTokBusinessClient:
    """TikTok API for Business v1.3 client for owned-account comments."""

    def __init__(
        self,
        access_token: str,
        *,
        base_url: str | None = None,
        timeout: float | None = None,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        self.access_token = access_token
        self.base_url = (base_url or settings.tiktok_business_api_url).rstrip("/")
        self.timeout = timeout or settings.tiktok_request_timeout_seconds
        self.transport = transport

    async def list_comments(
        self,
        *,
        business_id: str,
        video_id: str,
        cursor: str | None = None,
        max_count: int = 50,
    ) -> dict[str, Any]:
        params: dict[str, Any] = {
            "business_id": business_id,
            "video_id": video_id,
            "max_count": max_count,
        }
        if cursor:
            params["cursor"] = cursor
        return await self._request("GET", "/business/comment/list/", params=params)

    async def list_replies(
        self, *, business_id: str, comment_id: str, cursor: str | None = None
    ) -> dict[str, Any]:
        params = {"business_id": business_id, "comment_id": comment_id}
        if cursor:
            params["cursor"] = cursor
        return await self._request(
            "GET", "/business/comment/reply/list/", params=params
        )

    async def reply(
        self, *, business_id: str, video_id: str, comment_id: str, text: str
    ) -> dict[str, Any]:
        return await self._request(
            "POST",
            "/business/comment/reply/create/",
            json={
                "business_id": business_id,
                "video_id": video_id,
                "comment_id": comment_id,
                "text": text,
            },
        )

    async def set_hidden(
        self, *, business_id: str, comment_id: str, hidden: bool
    ) -> dict[str, Any]:
        return await self._request(
            "POST",
            "/business/comment/hide/",
            json={"business_id": business_id, "comment_id": comment_id, "is_hidden": hidden},
        )

    async def set_liked(
        self, *, business_id: str, comment_id: str, liked: bool
    ) -> dict[str, Any]:
        return await self._request(
            "POST",
            "/business/comment/like/",
            json={"business_id": business_id, "comment_id": comment_id, "like": liked},
        )

    async def delete_owned_comment(
        self, *, business_id: str, comment_id: str
    ) -> dict[str, Any]:
        return await self._request(
            "POST",
            "/business/comment/delete/",
            json={"business_id": business_id, "comment_id": comment_id},
        )

    async def _request(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        json: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        async with httpx.AsyncClient(
            timeout=self.timeout, transport=self.transport
        ) as client:
            try:
                response = await client.request(
                    method,
                    f"{self.base_url}{path}",
                    params=params,
                    json=json,
                    headers={
                        "Access-Token": self.access_token,
                        "Content-Type": "application/json",
                    },
                )
            except httpx.HTTPError as exc:
                raise TikTokApiError(f"TikTok Business request failed: {exc}") from exc

        try:
            payload = response.json()
        except ValueError as exc:
            raise TikTokApiError(
                "TikTok Business returned a non-JSON response",
                status_code=response.status_code,
            ) from exc
        code = payload.get("code")
        if response.is_error or code not in (None, 0):
            raise TikTokApiError(
                payload.get("message") or "TikTok Business request failed",
                code=code,
                status_code=response.status_code,
                request_id=payload.get("request_id"),
            )
        return payload.get("data", {})
