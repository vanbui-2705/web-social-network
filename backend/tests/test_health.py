from __future__ import annotations

import httpx
import pytest


@pytest.mark.asyncio
async def test_liveness_and_request_id(app):
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/health/live", headers={"X-Request-ID": "test-request"})

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "smm-backend"}
    assert response.headers["X-Request-ID"] == "test-request"
    assert float(response.headers["X-Response-Time-Ms"]) >= 0


@pytest.mark.asyncio
async def test_readiness_is_unavailable_without_started_dependencies(app):
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/health/ready")

    assert response.status_code == 503
    assert response.json() == {
        "status": "not_ready",
        "checks": {"database": False, "redis": False},
    }


@pytest.mark.asyncio
async def test_validation_errors_use_api_error_contract(app):
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post("/api/v1/auth/login", json={})

    body = response.json()
    assert response.status_code == 422
    assert body["error"]["code"] == "validation_error"
    assert body["error"]["request_id"] == response.headers["X-Request-ID"]
    assert body["error"]["details"]
