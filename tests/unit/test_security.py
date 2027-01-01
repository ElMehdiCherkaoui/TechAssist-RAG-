from datetime import timedelta
import pytest

from app.core.exceptions import AuthenticationError
from app.core.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)


def test_password_hashing_and_verification():
    plain = "StrongPass123!"
    hashed = hash_password(plain)
    assert hashed != plain
    assert verify_password(plain, hashed) is True
    assert verify_password("WrongPass!", hashed) is False


def test_jwt_create_and_decode_valid_token():
    token = create_access_token(subject="42")
    assert decode_access_token(token) == "42"


def test_jwt_expired_token_raises_authentication_error():
    expired_token = create_access_token(subject="42", expires_delta=timedelta(seconds=-5))
    with pytest.raises(AuthenticationError):
        decode_access_token(expired_token)


def test_jwt_tampered_token_raises_authentication_error():
    with pytest.raises(AuthenticationError):
        decode_access_token("not.a.valid.jwt.token")