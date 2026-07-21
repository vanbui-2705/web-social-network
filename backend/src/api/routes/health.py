"""Liveness and dependency readiness endpoints."""
from fastapi import APIRouter, status
from fastapi.responses import JSONResponse

from src.config.database import database_ready
from src.config.redis_client import redis_ready

router = APIRouter()


@router.get("/live")
async def live() -> dict[str, str]:
    return {"status": "ok", "service": "smm-backend"}


@router.get("/ready")
async def ready():
    checks = {
        "database": await database_ready(),
        "redis": await redis_ready(),
    }
    is_ready = all(checks.values())
    payload = {"status": "ready" if is_ready else "not_ready", "checks": checks}
    if not is_ready:
        return JSONResponse(payload, status_code=status.HTTP_503_SERVICE_UNAVAILABLE)
    return payload
