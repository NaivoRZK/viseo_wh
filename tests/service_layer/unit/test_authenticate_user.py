import pytest
from unittest.mock import MagicMock
from viseo_wh.service_layer.auth import authenticate_user
from viseo_wh.domain import UserDTO


class TestAuthenticateUser:
    def test_successful_authentication(self):
        mock_repo = MagicMock()
        mock_repo.get_user_by_credentials.return_value = {
            "id": 42,
            "email": "test@example.com",
            "login": "test@example.com"
        }

        user_dto = authenticate_user(
            login="test@example.com",
            password_raw="securePass123",
            repo=mock_repo
        )

        assert user_dto.user_id == 42
        assert user_dto.email == "test@example.com"
        assert user_dto.login == "test@example.com"
        mock_repo.get_user_by_credentials.assert_called_once_with(
            login="test@example.com",
            password="securePass123"
        )

    def test_successful_authentication_with_admin(self):
        mock_repo = MagicMock()
        mock_repo.get_user_by_credentials.return_value = {
            "id": 1,
            "email": "admin@company.com",
            "login": "admin"
        }

        user_dto = authenticate_user(
            login="admin",
            password_raw="adminPass",
            repo=mock_repo
        )

        assert user_dto.user_id == 1
        assert user_dto.login == "admin"

    def test_invalid_login_raises_exception(self):
        mock_repo = MagicMock()

        with pytest.raises(Exception, match="Erreur de format"):
            authenticate_user(
                login="invalid-login",
                password_raw="securePass123",
                repo=mock_repo
            )

        mock_repo.get_user_by_credentials.assert_not_called()

    def test_empty_password_raises_exception(self):
        mock_repo = MagicMock()

        with pytest.raises(Exception, match="Erreur de format"):
            authenticate_user(
                login="test@example.com",
                password_raw="",
                repo=mock_repo
            )

        mock_repo.get_user_by_credentials.assert_not_called()

    def test_whitespace_only_password_raises_exception(self):
        mock_repo = MagicMock()

        with pytest.raises(Exception, match="Erreur de format"):
            authenticate_user(
                login="test@example.com",
                password_raw="   ",
                repo=mock_repo
            )

        mock_repo.get_user_by_credentials.assert_not_called()

    def test_odoo_auth_failure_raises_exception(self):
        mock_repo = MagicMock()
        mock_repo.get_user_by_credentials.return_value = None

        with pytest.raises(Exception, match="identifiants Odoo incorrects"):
            authenticate_user(
                login="test@example.com",
                password_raw="wrongPass",
                repo=mock_repo
            )

    def test_repository_email_is_passed_through(self):
        mock_repo = MagicMock()
        mock_repo.get_user_by_credentials.return_value = {
            "id": 42,
            "email": "test@example.com",
            "login": "testuser"
        }

        user_dto = authenticate_user(
            login="test@example.com",
            password_raw="securePass123",
            repo=mock_repo
        )

        assert user_dto.email == "test@example.com"
