import pytest
from unittest.mock import MagicMock
from viseo_wh.service_layer.auth import authenticate_by_pin
from viseo_wh.domain import UserDTO


class TestAuthenticateByPin:
    def test_successful_authentication_by_pin(self):
        mock_repo = MagicMock()
        mock_repo.get_employee_by_pin.return_value = {
            "employee_id": 10,
            "name": "John Doe",
            "pin": "1234",
            "work_email": "john@example.com",
            "user_id": 42
        }

        user_dto = authenticate_by_pin(pin_raw="1234", repo=mock_repo)

        assert user_dto.user_id == 42
        assert user_dto.email == "john@example.com"
        assert user_dto.login == "John Doe"
        mock_repo.get_employee_by_pin.assert_called_once_with(pin="1234")

    def test_invalid_pin_format_raises_exception(self):
        mock_repo = MagicMock()

        with pytest.raises(Exception, match="Erreur de format"):
            authenticate_by_pin(pin_raw="abc", repo=mock_repo)

        mock_repo.get_employee_by_pin.assert_not_called()

    def test_empty_pin_raises_exception(self):
        mock_repo = MagicMock()

        with pytest.raises(Exception, match="Erreur de format"):
            authenticate_by_pin(pin_raw="", repo=mock_repo)

        mock_repo.get_employee_by_pin.assert_not_called()

    def test_pin_too_short_raises_exception(self):
        mock_repo = MagicMock()

        with pytest.raises(Exception, match="Erreur de format"):
            authenticate_by_pin(pin_raw="123", repo=mock_repo)

        mock_repo.get_employee_by_pin.assert_not_called()

    def test_employee_not_found_raises_exception(self):
        mock_repo = MagicMock()
        mock_repo.get_employee_by_pin.return_value = None

        with pytest.raises(Exception, match="code PIN incorrect ou employé non trouvé"):
            authenticate_by_pin(pin_raw="9999", repo=mock_repo)

    def test_employee_without_user_id_raises_exception(self):
        mock_repo = MagicMock()
        mock_repo.get_employee_by_pin.return_value = {
            "employee_id": 10,
            "name": "Jane Doe",
            "pin": "5678",
            "work_email": "jane@example.com",
            "user_id": None
        }

        with pytest.raises(Exception, match="n'a pas de compte utilisateur associé"):
            authenticate_by_pin(pin_raw="5678", repo=mock_repo)

    def test_employee_with_false_user_id_raises_exception(self):
        mock_repo = MagicMock()
        mock_repo.get_employee_by_pin.return_value = {
            "employee_id": 10,
            "name": "Jane Doe",
            "pin": "5678",
            "work_email": "jane@example.com",
            "user_id": False
        }

        with pytest.raises(Exception, match="n'a pas de compte utilisateur associé"):
            authenticate_by_pin(pin_raw="5678", repo=mock_repo)

    def test_repository_is_called_with_validated_pin(self):
        mock_repo = MagicMock()
        mock_repo.get_employee_by_pin.return_value = {
            "employee_id": 10,
            "name": "Test User",
            "pin": "0001",
            "work_email": "test@example.com",
            "user_id": 99
        }

        authenticate_by_pin(pin_raw="0001", repo=mock_repo)

        mock_repo.get_employee_by_pin.assert_called_once_with(pin="0001")

    def test_pin_with_letters_does_not_call_repository(self):
        mock_repo = MagicMock()

        with pytest.raises(Exception):
            authenticate_by_pin(pin_raw="abcd", repo=mock_repo)

        mock_repo.get_employee_by_pin.assert_not_called()

    def test_user_dto_with_empty_work_email(self):
        mock_repo = MagicMock()
        mock_repo.get_employee_by_pin.return_value = {
            "employee_id": 10,
            "name": "No Email User",
            "pin": "4444",
            "work_email": "",
            "user_id": 55
        }

        user_dto = authenticate_by_pin(pin_raw="4444", repo=mock_repo)

        assert user_dto.user_id == 55
        assert user_dto.email == ""
        assert user_dto.login == "No Email User"
