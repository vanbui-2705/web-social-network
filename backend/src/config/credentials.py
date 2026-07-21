"""Encryption boundary for provider credentials stored in PostgreSQL."""
from __future__ import annotations

import base64
import hashlib

from cryptography.fernet import Fernet, InvalidToken

from src.config.settings import settings

PREFIX = "enc:v1:"


def _fernet() -> Fernet:
    configured_key = settings.credential_encryption_key.strip()
    if configured_key:
        key = configured_key.encode()
    elif settings.environment.lower() != "production":
        digest = hashlib.sha256(settings.secret_key.encode()).digest()
        key = base64.urlsafe_b64encode(digest)
    else:
        raise RuntimeError("Credential encryption is not configured")
    return Fernet(key)


def encrypt_credential(value: str | None) -> str | None:
    if value is None:
        return None
    if value.startswith(PREFIX):
        return value
    encrypted = _fernet().encrypt(value.encode()).decode()
    return f"{PREFIX}{encrypted}"


def decrypt_credential(value: str | None) -> str | None:
    if value is None:
        return None
    if not value.startswith(PREFIX):
        if settings.environment.lower() == "production":
            raise ValueError("Refusing to read an unencrypted production credential")
        return value
    try:
        return _fernet().decrypt(value.removeprefix(PREFIX).encode()).decode()
    except InvalidToken as exc:
        raise ValueError("Credential cannot be decrypted with the configured key") from exc
