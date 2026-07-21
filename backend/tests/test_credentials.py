from __future__ import annotations

from src.config.credentials import PREFIX, decrypt_credential, encrypt_credential


def test_provider_credential_round_trip_is_encrypted():
    encrypted = encrypt_credential("provider-secret")

    assert encrypted is not None
    assert encrypted.startswith(PREFIX)
    assert "provider-secret" not in encrypted
    assert decrypt_credential(encrypted) == "provider-secret"


def test_encrypt_is_idempotent_for_already_encrypted_value():
    encrypted = encrypt_credential("provider-secret")

    assert encrypt_credential(encrypted) == encrypted
