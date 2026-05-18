import pytest
from unittest.mock import MagicMock
from viseo_wh.entrypoints.auth_routes import create_app


@pytest.fixture
def mock_repo():
    return MagicMock()


@pytest.fixture
def client(mock_repo):
    app = create_app(repo=mock_repo)
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


def get_cookie_value(response, name):
    for header in response.headers.getlist("Set-Cookie"):
        if header.startswith(f"{name}="):
            return header.split(";")[0].split("=", 1)[1]
    return None


class TestLoginRoute:
    def test_login_success_returns_tokens(self, client, mock_repo):
        mock_repo.get_user_by_credentials.return_value = {
            "id": 42,
            "email": "test@example.com",
            "login": "test@example.com"
        }

        response = client.post("/login", json={
            "login": "test@example.com",
            "password": "securePass123"
        })

        assert response.status_code == 200
        data = response.get_json()
        assert data["id"] == 42
        assert data["email"] == "test@example.com"
        assert get_cookie_value(response, "access_token") is not None
        assert get_cookie_value(response, "refresh_token") is not None

    def test_login_failure_returns_401(self, client, mock_repo):
        mock_repo.get_user_by_credentials.return_value = None

        response = client.post("/login", json={
            "login": "test@example.com",
            "password": "wrong"
        })

        assert response.status_code == 401

    def test_login_missing_fields_returns_401(self, client, mock_repo):
        response = client.post("/login", json={
            "login": "test@example.com"
        })

        assert response.status_code == 401


class TestLoginPinRoute:
    def test_login_pin_success_returns_tokens(self, client, mock_repo):
        mock_repo.get_employee_by_pin.return_value = {
            "employee_id": 10,
            "name": "John Doe",
            "pin": "1234",
            "work_email": "john@example.com",
            "user_id": 42
        }

        response = client.post("/login-pin", json={
            "pin": "1234"
        })

        assert response.status_code == 200
        data = response.get_json()
        assert data["id"] == 42
        assert data["login"] == "John Doe"
        assert get_cookie_value(response, "access_token") is not None
        assert get_cookie_value(response, "refresh_token") is not None

    def test_login_pin_invalid_returns_401(self, client, mock_repo):
        mock_repo.get_employee_by_pin.return_value = None

        response = client.post("/login-pin", json={
            "pin": "9999"
        })

        assert response.status_code == 401

    def test_login_pin_missing_returns_401(self, client, mock_repo):
        response = client.post("/login-pin", json={})

        assert response.status_code == 401

    def test_login_pin_employee_without_user_returns_401(self, client, mock_repo):
        mock_repo.get_employee_by_pin.return_value = {
            "employee_id": 10,
            "name": "No User",
            "pin": "1234",
            "work_email": "",
            "user_id": None
        }

        response = client.post("/login-pin", json={
            "pin": "1234"
        })

        assert response.status_code == 401


class TestRefreshRoute:
    def test_refresh_success(self, client, mock_repo):
        from viseo_wh.service_layer.token_service import generate_refresh_token
        refresh_token = generate_refresh_token(user_id=42)

        client.set_cookie("refresh_token", refresh_token)
        response = client.post("/refresh")

        assert response.status_code == 200
        assert get_cookie_value(response, "access_token") is not None
        assert get_cookie_value(response, "refresh_token") is not None

    def test_refresh_missing_token_returns_401(self, client, mock_repo):
        response = client.post("/refresh")

        assert response.status_code == 401

    def test_refresh_invalid_token_returns_401(self, client, mock_repo):
        client.set_cookie("refresh_token", "invalid.token.here")
        response = client.post("/refresh")

        assert response.status_code == 401


class TestLogoutRoute:
    def test_logout_clears_cookies(self, client, mock_repo):
        response = client.post("/logout")

        assert response.status_code == 200
        access = get_cookie_value(response, "access_token")
        refresh = get_cookie_value(response, "refresh_token")
        assert access is not None or access == ""
        assert refresh is not None or refresh == ""


class TestMeRoute:
    def test_me_returns_user_info(self, client, mock_repo):
        from viseo_wh.service_layer.token_service import generate_access_token
        access_token = generate_access_token(
            user_id=42, email="test@example.com", login="test"
        )

        client.set_cookie("access_token", access_token)
        response = client.get("/me")

        assert response.status_code == 200
        data = response.get_json()
        assert data["id"] == 42
        assert data["email"] == "test@example.com"
        assert data["login"] == "test"

    def test_me_without_token_returns_401(self, client, mock_repo):
        response = client.get("/me")

        assert response.status_code == 401

    def test_me_with_expired_token_returns_401(self, client, mock_repo):
        from viseo_wh.service_layer import token_service
        old_delta = token_service.ACCESS_TOKEN_EXPIRATION_MINUTES
        token_service.ACCESS_TOKEN_EXPIRATION_MINUTES = 0
        from viseo_wh.service_layer.token_service import generate_access_token
        access_token = generate_access_token(
            user_id=42, email="test@example.com", login="test"
        )
        token_service.ACCESS_TOKEN_EXPIRATION_MINUTES = old_delta

        client.set_cookie("access_token", access_token)
        response = client.get("/me")

        assert response.status_code == 401

    def test_me_with_refresh_token_returns_403(self, client, mock_repo):
        from viseo_wh.service_layer.token_service import generate_refresh_token
        refresh_token = generate_refresh_token(user_id=42)

        client.set_cookie("access_token", refresh_token)
        response = client.get("/me")

        assert response.status_code == 403
