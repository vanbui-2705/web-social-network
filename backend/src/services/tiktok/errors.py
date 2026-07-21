from __future__ import annotations


class TikTokApiError(RuntimeError):
    """Normalized error returned by either official TikTok API family."""

    def __init__(
        self,
        message: str,
        *,
        code: str | int | None = None,
        status_code: int = 502,
        request_id: str | None = None,
    ) -> None:
        super().__init__(message)
        self.code = code
        self.status_code = status_code
        self.request_id = request_id
