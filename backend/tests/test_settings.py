from __future__ import annotations

import pytest
from pydantic import ValidationError

from src.config.settings import DEFAULT_SECRET_KEY, Settings


def test_cors_origins_are_trimmed():
    config = Settings(
        _env_file=None,
        cors_origins="http://localhost:3000, https://example.test ,",
    )

    assert config.cors_origin_list == ["http://localhost:3000", "https://example.test"]


def test_production_rejects_default_secret():
    with pytest.raises(ValidationError, match="SECRET_KEY"):
        Settings(_env_file=None, environment="production", secret_key=DEFAULT_SECRET_KEY)


def test_production_accepts_strong_non_default_secret():
    config = Settings(
        _env_file=None,
        environment="production",
        secret_key="a-unique-production-secret-that-is-long-enough",
        credential_encryption_key="AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA=",
    )

    assert config.environment == "production"
