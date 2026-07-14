"""
Social Media Manager - FastAPI Backend
Entry point: uvicorn main:app --reload --port 8000
"""
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config.settings import settings
from config.database import init_db, close_db
from config.redis_client import init_redis, close_redis


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup & Shutdown hooks"""
    await init_db()
    await init_redis()
    print("OK Backend started: DB + Redis connected")
    yield
    await close_db()
    await close_redis()
    print("Bye Backend shut down")


app = FastAPI(
    title="Social Media Manager API",
    description="Unified TikTok + Threads management",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins.split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health_check():
    return {"status": "ok", "service": "smm-backend"}


# Routers
from api.routes import auth, channels, videos, threads, comments, messages, followers, analytics, reports, ai, staff  # noqa

app.include_router(auth.router, prefix="/api/v1/auth", tags=["Auth"])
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


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
