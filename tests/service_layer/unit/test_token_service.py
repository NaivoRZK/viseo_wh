import pytest
import jwt
from viseo_wh.service_layer.token_service import (
    generate_access_token,
    generate_refresh_token,
    decode_token,
    SECRET_KEY,
    ALGORITHM,
)

class TestAccessToken:
    def test_generate_access_token_returns_valid_jwt(self):
        token = generate_access_token(user_id=1, email="test@example.com", login="testuser")
        assert token is not None
        assert isinstance(token, str)
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        assert payload["type"] == "access"
        assert payload["user_id"] == 1
        assert payload["email"] == "test@example.com"
        assert payload["login"] == "testuser"

    def test_access_token_expires_in_15_minutes(self):
        from datetime import datetime, timedelta, timezone
        token = generate_access_token(user_id=1, email="test@example.com", login="testuser")
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        now = datetime.now(timezone.utc)
        assert payload["exp"] - payload["iat"] == 15 * 60

    def test_decode_access_token_returns_payload(self):
        token = generate_access_token(user_id=42, email="admin@example.com", login="admin")
        payload = decode_token(token)
        assert payload["user_id"] == 42
        assert payload["type"] == "access"


class TestRefreshToken:
    def test_generate_refresh_token_returns_valid_jwt(self):
        token = generate_refresh_token(user_id=1)
        assert token is not None
        assert isinstance(token, str)
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        assert payload["type"] == "refresh"
        assert payload["user_id"] == 1
        assert "jti" in payload

    def test_refresh_token_expires_in_7_days(self):
        from datetime import datetime, timedelta, timezone
        token = generate_refresh_token(user_id=1)
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        now = datetime.now(timezone.utc)
        assert payload["exp"] - payload["iat"] == 7 * 24 * 3600

    def test_refresh_token_has_unique_jti(self):
        token1 = generate_refresh_token(user_id=1)
        token2 = generate_refresh_token(user_id=1)
        payload1 = jwt.decode(token1, SECRET_KEY, algorithms=[ALGORITHM])
        payload2 = jwt.decode(token2, SECRET_KEY, algorithms=[ALGORITHM])
        assert payload1["jti"] != payload2["jti"]

    def test_decode_refresh_token_returns_payload(self):
        token = generate_refresh_token(user_id=42)
        payload = decode_token(token)
        assert payload["user_id"] == 42
        assert payload["type"] == "refresh"


class TestTokenValidation:
    def test_decode_invalid_token_raises_error(self):
        with pytest.raises(jwt.InvalidTokenError):
            decode_token("invalid.token.here")

    def test_decode_expired_access_token_raises_error(self, monkeypatch):
        from viseo_wh.service_layer import token_service
        old_delta = token_service.ACCESS_TOKEN_EXPIRATION_MINUTES
        token_service.ACCESS_TOKEN_EXPIRATION_MINUTES = 0
        token = generate_access_token(user_id=1, email="test@example.com", login="testuser")
        token_service.ACCESS_TOKEN_EXPIRATION_MINUTES = old_delta
        with pytest.raises(jwt.ExpiredSignatureError):
            decode_token(token)

    def test_decode_expired_refresh_token_raises_error(self, monkeypatch):
        from viseo_wh.service_layer import token_service
        old_delta = token_service.REFRESH_TOKEN_EXPIRATION_DAYS
        token_service.REFRESH_TOKEN_EXPIRATION_DAYS = 0
        token = generate_refresh_token(user_id=1)
        token_service.REFRESH_TOKEN_EXPIRATION_DAYS = old_delta
        with pytest.raises(jwt.ExpiredSignatureError):
            decode_token(token)

    def test_access_and_refresh_token_types_are_different(self):
        access = generate_access_token(user_id=1, email="test@example.com", login="testuser")
        refresh = generate_refresh_token(user_id=1)
        access_payload = jwt.decode(access, SECRET_KEY, algorithms=[ALGORITHM])
        refresh_payload = jwt.decode(refresh, SECRET_KEY, algorithms=[ALGORITHM])
        assert access_payload["type"] == "access"
        assert refresh_payload["type"] == "refresh"
