"""Social Media Manager FastAPI application entry point."""
from __future__ import annotations

import logging
import time
import uuid
from contextlib import asynccontextmanager
from typing import AsyncIterator, Callable

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from src.api.routes import (
    ai,
    accounts,
    analytics,
    auth,
    channels,
    comments,
    followers,
    health,
    jobs,
    messages,
    reports,
    staff,
    threads,
    videos,
)
from src.config.database import close_db, init_db
from src.config.logging_config import configure_logging
from src.config.redis_client import close_redis, init_redis
from src.config.settings import settings

logger = logging.getLogger("smm.api")
configure_logging(settings.log_level)


@asynccontextmanager
async def application_lifespan(_: FastAPI) -> AsyncIterator[None]:
    db_started = False
    redis_started = False
    try:
        await init_db()
        db_started = True
        await init_redis()
        redis_started = True
        logger.info("backend_started")
        yield
    finally:
        if redis_started:
            await close_redis()
        if db_started:
            await close_db()
        logger.info("backend_stopped")


@asynccontextmanager
async def test_lifespan(_: FastAPI) -> AsyncIterator[None]:
    """Dependency-free lifespan used by unit tests."""
    yield


def _error_payload(request: Request, code: str, message: str, details=None) -> dict:
    return {
        "error": {
            "code": code,
            "message": message,
            "details": details,
            "request_id": getattr(request.state, "request_id", None),
        }
    }


def create_app(*, start_dependencies: bool = True) -> FastAPI:
    """Create an application instance; dependency startup can be skipped in tests."""
    app = FastAPI(
        title="Social Media Manager API",
        description="Unified TikTok + Threads management",
        version="1.0.0",
        lifespan=application_lifespan if start_dependencies else test_lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.middleware("http")
    async def request_context(request: Request, call_next: Callable):
        request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
        request.state.request_id = request_id
        started = time.perf_counter()
        response = await call_next(request)
        response.headers["X-Request-ID"] = request_id
        duration_ms = (time.perf_counter() - started) * 1000
        response.headers["X-Response-Time-Ms"] = f"{duration_ms:.2f}"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        logger.info(
            "request_completed",
            extra={
                "request_id": request_id,
                "method": request.method,
                "path": request.url.path,
                "status_code": response.status_code,
                "duration_ms": round(duration_ms, 2),
            },
        )
        return response

    @app.exception_handler(HTTPException)
    async def http_exception_handler(request: Request, exc: HTTPException):
        message = exc.detail if isinstance(exc.detail, str) else "Request failed"
        details = None if isinstance(exc.detail, str) else exc.detail
        return JSONResponse(
            _error_payload(request, f"http_{exc.status_code}", message, details),
            status_code=exc.status_code,
            headers=exc.headers,
        )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError):
        return JSONResponse(
            _error_payload(request, "validation_error", "Request validation failed", exc.errors()),
            status_code=422,
        )

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception):
        logger.exception(
            "unhandled_request_error",
            extra={"request_id": getattr(request.state, "request_id", None)},
        )
        return JSONResponse(
            _error_payload(request, "internal_error", "An unexpected error occurred"),
            status_code=500,
        )

    app.include_router(health.router, prefix="/health", tags=["System"])
    app.include_router(auth.router, prefix="/api/v1/auth", tags=["Auth"])
    app.include_router(accounts.router, prefix="/api/v1/accounts", tags=["Accounts"])
    app.include_router(staff.router, prefix="/api/v1/staff", tags=["Staff"])
    app.include_router(channels.router, prefix="/api/v1/channels", tags=["Channels"])
    app.include_router(videos.router, prefix="/api/v1/videos", tags=["Videos"])
    app.include_router(threads.router, prefix="/api/v1/threads", tags=["Threads"])
    app.include_router(comments.router, prefix="/api/v1/comments", tags=["Comments"])
    app.include_router(messages.router, prefix="/api/v1/messages", tags=["Messages"])
    app.include_router(followers.router, prefix="/api/v1/followers", tags=["Followers"])
    app.include_router(analytics.router, prefix="/api/v1/analytics", tags=["Analytics"])
    app.include_router(reports.router, prefix="/api/v1/reports", tags=["Reports"])
    app.include_router(ai.router, prefix="/api/v1/ai", tags=["AI"])
    app.include_router(jobs.router, prefix="/api/v1/jobs", tags=["Jobs"])

    # Compatibility endpoint for existing probes.
    @app.get("/health", include_in_schema=False)
    async def legacy_health() -> dict[str, str]:
        return {"status": "ok", "service": "smm-backend"}

    return app


app = create_app()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
