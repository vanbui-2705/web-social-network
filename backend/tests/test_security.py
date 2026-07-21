from __future__ import annotations

from src.config.security import create_access_token, create_refresh_token, decode_token


def test_access_token_round_trip():
    token = create_access_token({"sub": "user-1", "role": "admin"})
    payload = decode_token(token)

    assert payload is not None
    assert payload["sub"] == "user-1"
    assert payload["role"] == "admin"
    assert payload["type"] == "access"
    assert "exp" in payload


def test_refresh_token_is_typed_separately():
    token = create_refresh_token({"sub": "user-1"})
    payload = decode_token(token)

    assert payload is not None
    assert payload["type"] == "refresh"


def test_invalid_token_returns_none():
    assert decode_token("not-a-jwt") is None
