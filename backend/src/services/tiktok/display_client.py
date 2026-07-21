from __future__ import annotations

import asyncio
from collections.abc import Sequence
from typing import Any
from urllib.parse import urlencode

import httpx

from src.config.settings import settings
from src.services.tiktok.errors import TikTokApiError


DEFAULT_VIDEO_FIELDS = (
    "id,create_time,cover_image_url,share_url,video_description,duration,"
    "title,embed_link,like_count,comment_count,share_count,view_count"
)
DEFAULT_USER_FIELDS = (
    "open_id,union_id,avatar_url,display_name,profile_deep_link,"
    "is_verified,follower_count,following_count,likes_count,video_count"
)


class TikTokDisplayClient:
    """Client for Login Kit and Display API v2 using a user's OAuth token."""

    def __init__(
        self,
        *,
        base_url: str | None = None,
        timeout: float | None = None,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        self.base_url = (base_url or settings.tiktok_display_api_url).rstrip("/")
        self.timeout = timeout or settings.tiktok_request_timeout_seconds
        self.transport = transport

    def authorization_url(self, *, state: str, scopes: Sequence[str]) -> str:
        query = urlencode(
            {
                "client_key": settings.tiktok_client_key,
                "response_type": "code",
                "scope": ",".join(scopes),
                "redirect_uri": settings.tiktok_redirect_uri,
                "state": state,
            }
        )
        return f"https://www.tiktok.com/v2/auth/authorize/?{query}"

    async def exchange_code(self, code: str) -> dict[str, Any]:
        return await self._token_request(
            {
                "client_key": settings.tiktok_client_key,
                "client_secret": settings.tiktok_client_secret,
                "code": code,
                "grant_type": "authorization_code",
                "redirect_uri": settings.tiktok_redirect_uri,
            }
        )

    async def refresh_token(self, refresh_token: str) -> dict[str, Any]:
        return await self._token_request(
            {
                "client_key": settings.tiktok_client_key,
                "client_secret": settings.tiktok_client_secret,
                "grant_type": "refresh_token",
                "refresh_token": refresh_token,
            }
        )

    async def get_user_info(
        self, access_token: str, *, fields: str = DEFAULT_USER_FIELDS
    ) -> dict[str, Any]:
        data = await self._request(
            "GET",
            "/v2/user/info/",
            access_token=access_token,
            params={"fields": fields},
        )
        return data.get("user", data)

    async def list_videos(
        self,
        access_token: str,
        *,
        cursor: int | None = None,
        max_count: int = 20,
        fields: str = DEFAULT_VIDEO_FIELDS,
    ) -> dict[str, Any]:
        if not 1 <= max_count <= 20:
            raise ValueError("max_count must be between 1 and 20")
        body: dict[str, Any] = {"max_count": max_count}
        if cursor is not None:
            body["cursor"] = cursor
        return await self._request(
            "POST",
            "/v2/video/list/",
            access_token=access_token,
            params={"fields": fields},
            json=body,
        )

    async def query_videos(
        self,
        access_token: str,
        video_ids: Sequence[str],
        *,
        fields: str = DEFAULT_VIDEO_FIELDS,
    ) -> list[dict[str, Any]]:
        if not 1 <= len(video_ids) <= 20:
            raise ValueError("video_ids must contain between 1 and 20 IDs")
        data = await self._request(
            "POST",
            "/v2/video/query/",
            access_token=access_token,
            params={"fields": fields},
            json={"filters": {"video_ids": list(video_ids)}},
        )
        return data.get("videos", [])

    async def _token_request(self, form: dict[str, str]) -> dict[str, Any]:
        for attempt in range(settings.tiktok_request_max_attempts):
            async with httpx.AsyncClient(timeout=self.timeout, transport=self.transport) as client:
                try:
                    response = await client.post(f"{self.base_url}/v2/oauth/token/", data=form, headers={"Content-Type": "application/x-www-form-urlencoded"})
                    return self._parse_response(response)
                except (httpx.HTTPError, TikTokApiError) as exc:
                    retryable = isinstance(exc, httpx.HTTPError) or exc.status_code == 429 or exc.status_code >= 500
                    if not retryable or attempt + 1 >= settings.tiktok_request_max_attempts:
                        if isinstance(exc, TikTokApiError): raise
                        raise TikTokApiError(f"TikTok OAuth request failed: {exc}") from exc
            await asyncio.sleep(2 ** attempt)
        raise TikTokApiError("TikTok OAuth retry limit reached")

    async def _request(
        self,
        method: str,
        path: str,
        *,
        access_token: str,
        params: dict[str, Any] | None = None,
        json: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        for attempt in range(settings.tiktok_request_max_attempts):
            async with httpx.AsyncClient(timeout=self.timeout, transport=self.transport) as client:
                try:
                    response = await client.request(method, f"{self.base_url}{path}", params=params, json=json, headers={"Authorization": f"Bearer {access_token}", "Content-Type": "application/json"})
                    payload = self._parse_response(response)
                    return payload.get("data", payload)
                except (httpx.HTTPError, TikTokApiError) as exc:
                    retryable = isinstance(exc, httpx.HTTPError) or exc.status_code == 429 or exc.status_code >= 500
                    if not retryable or attempt + 1 >= settings.tiktok_request_max_attempts:
                        if isinstance(exc, TikTokApiError): raise
                        raise TikTokApiError(f"TikTok API request failed: {exc}") from exc
            await asyncio.sleep(2 ** attempt)
        raise TikTokApiError("TikTok API retry limit reached")

    @staticmethod
    def _parse_response(response: httpx.Response) -> dict[str, Any]:
        try:
            payload = response.json()
        except ValueError as exc:
            raise TikTokApiError(
                "TikTok returned a non-JSON response", status_code=response.status_code
            ) from exc

        error = payload.get("error") or {}
        code = error.get("code")
        if response.is_error or (code and code != "ok") or payload.get("error_description"):
            raise TikTokApiError(
                error.get("message")
                or payload.get("error_description")
                or payload.get("message")
                or "TikTok request failed",
                code=code or payload.get("error"),
                status_code=response.status_code,
                request_id=error.get("log_id"),
            )
        return payload.get("data", payload)
