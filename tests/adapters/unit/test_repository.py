import pytest
from unittest.mock import MagicMock, patch
from viseo_wh.adapters.repository import OdooRepository


class TestGetUserByCredentials:
    @patch("viseo_wh.adapters.repository.xmlrpc.client")
    def test_successful_authentication(self, mock_xmlrpc):
        mock_common = MagicMock()
        mock_common.authenticate.return_value = 42

        mock_models = MagicMock()
        mock_models.execute_kw.return_value = [{
            "id": 42,
            "login": "test@example.com",
            "email": "test@example.com"
        }]

        mock_xmlrpc.ServerProxy.side_effect = [mock_common, mock_models]

        repo = OdooRepository(url="http://localhost:8069", db="testdb")
        result = repo.get_user_by_credentials("test@example.com", "password")

        assert result is not None
        assert result["id"] == 42
        assert result["login"] == "test@example.com"
        assert result["email"] == "test@example.com"

    @patch("viseo_wh.adapters.repository.xmlrpc.client")
    def test_auth_failure_returns_none(self, mock_xmlrpc):
        mock_common = MagicMock()
        mock_common.authenticate.return_value = False

        mock_xmlrpc.ServerProxy.return_value = mock_common

        repo = OdooRepository(url="http://localhost:8069", db="testdb")
        result = repo.get_user_by_credentials("test@example.com", "wrong")

        assert result is None

    @patch("viseo_wh.adapters.repository.xmlrpc.client")
    def test_exception_returns_none(self, mock_xmlrpc):
        mock_common = MagicMock()
        mock_common.authenticate.side_effect = Exception("Connection error")

        mock_xmlrpc.ServerProxy.return_value = mock_common

        repo = OdooRepository(url="http://localhost:8069", db="testdb")
        result = repo.get_user_by_credentials("test@example.com", "password")

        assert result is None

    @patch("viseo_wh.adapters.repository.xmlrpc.client")
    def test_email_fallback_to_login(self, mock_xmlrpc):
        mock_common = MagicMock()
        mock_common.authenticate.return_value = 42

        mock_models = MagicMock()
        mock_models.execute_kw.return_value = [{
            "id": 42,
            "login": "test@example.com",
            "email": False
        }]

        mock_xmlrpc.ServerProxy.side_effect = [mock_common, mock_models]

        repo = OdooRepository(url="http://localhost:8069", db="testdb")
        result = repo.get_user_by_credentials("test@example.com", "password")

        assert result["email"] == "test@example.com"


class TestGetEmployeeByPin:
    @patch("viseo_wh.adapters.repository.xmlrpc.client")
    @patch("viseo_wh.adapters.repository.os.getenv")
    def test_successful_employee_lookup_by_pin(self, mock_getenv, mock_xmlrpc):
        mock_getenv.side_effect = lambda key, default=None: {
            "ODOO_URL": "http://localhost:8069",
            "ODOO_DB": "testdb",
            "ODOO_ADMIN_LOGIN": "admin",
            "ODOO_ADMIN_PASSWORD": "admin"
        }.get(key, default)

        mock_common = MagicMock()
        mock_common.authenticate.return_value = 1

        mock_models = MagicMock()
        mock_models.execute_kw.return_value = [{
            "id": 10,
            "name": "John Doe",
            "pin": "1234",
            "work_email": "john@example.com",
            "user_id": [42, "John Doe"]
        }]

        mock_xmlrpc.ServerProxy.side_effect = [mock_common, mock_models]

        repo = OdooRepository(url="http://localhost:8069", db="testdb")
        result = repo.get_employee_by_pin("1234")

        assert result is not None
        assert result["employee_id"] == 10
        assert result["name"] == "John Doe"
        assert result["pin"] == "1234"
        assert result["work_email"] == "john@example.com"
        assert result["user_id"] == 42

        mock_common.authenticate.assert_called_once()
        mock_models.execute_kw.assert_called_once()

    @patch("viseo_wh.adapters.repository.xmlrpc.client")
    @patch("viseo_wh.adapters.repository.os.getenv")
    def test_employee_not_found_returns_none(self, mock_getenv, mock_xmlrpc):
        mock_getenv.side_effect = lambda key, default=None: {
            "ODOO_URL": "http://localhost:8069",
            "ODOO_DB": "testdb",
            "ODOO_ADMIN_LOGIN": "admin",
            "ODOO_ADMIN_PASSWORD": "admin"
        }.get(key, default)

        mock_common = MagicMock()
        mock_common.authenticate.return_value = 1

        mock_models = MagicMock()
        mock_models.execute_kw.return_value = []

        mock_xmlrpc.ServerProxy.side_effect = [mock_common, mock_models]

        repo = OdooRepository(url="http://localhost:8069", db="testdb")
        result = repo.get_employee_by_pin("9999")

        assert result is None

    @patch("viseo_wh.adapters.repository.xmlrpc.client")
    @patch("viseo_wh.adapters.repository.os.getenv")
    def test_admin_auth_failure_returns_none(self, mock_getenv, mock_xmlrpc):
        mock_getenv.side_effect = lambda key, default=None: {
            "ODOO_URL": "http://localhost:8069",
            "ODOO_DB": "testdb",
            "ODOO_ADMIN_LOGIN": "admin",
            "ODOO_ADMIN_PASSWORD": "admin"
        }.get(key, default)

        mock_common = MagicMock()
        mock_common.authenticate.return_value = False

        mock_xmlrpc.ServerProxy.return_value = mock_common

        repo = OdooRepository(url="http://localhost:8069", db="testdb")
        result = repo.get_employee_by_pin("1234")

        assert result is None

    @patch("viseo_wh.adapters.repository.xmlrpc.client")
    @patch("viseo_wh.adapters.repository.os.getenv")
    def test_xmlrpc_exception_returns_none(self, mock_getenv, mock_xmlrpc):
        mock_getenv.side_effect = lambda key, default=None: {
            "ODOO_URL": "http://localhost:8069",
            "ODOO_DB": "testdb",
            "ODOO_ADMIN_LOGIN": "admin",
            "ODOO_ADMIN_PASSWORD": "admin"
        }.get(key, default)

        mock_common = MagicMock()
        mock_common.authenticate.return_value = 1

        mock_models = MagicMock()
        mock_models.execute_kw.side_effect = Exception("Connection error")

        mock_xmlrpc.ServerProxy.side_effect = [mock_common, mock_models]

        repo = OdooRepository(url="http://localhost:8069", db="testdb")
        result = repo.get_employee_by_pin("1234")

        assert result is None

    @patch("viseo_wh.adapters.repository.xmlrpc.client")
    @patch("viseo_wh.adapters.repository.os.getenv")
    def test_search_uses_correct_model_and_domain(self, mock_getenv, mock_xmlrpc):
        mock_getenv.side_effect = lambda key, default=None: {
            "ODOO_URL": "http://localhost:8069",
            "ODOO_DB": "testdb",
            "ODOO_ADMIN_LOGIN": "admin",
            "ODOO_ADMIN_PASSWORD": "admin"
        }.get(key, default)

        mock_common = MagicMock()
        mock_common.authenticate.return_value = 1

        mock_models = MagicMock()
        mock_models.execute_kw.return_value = [{
            "id": 10,
            "name": "Test",
            "pin": "1234",
            "work_email": "",
            "user_id": False
        }]

        mock_xmlrpc.ServerProxy.side_effect = [mock_common, mock_models]

        repo = OdooRepository(url="http://localhost:8069", db="testdb")
        repo.get_employee_by_pin("1234")

        call_args = mock_models.execute_kw.call_args
        positional_args = call_args[0]
        assert positional_args[3] == "hr.employee"
        assert positional_args[4] == "search_read"
        assert positional_args[5] == [[("pin", "=", "1234")]]
        assert positional_args[6] == {"fields": ["id", "name", "pin", "work_email", "user_id"]}

    @patch("viseo_wh.adapters.repository.xmlrpc.client")
    @patch("viseo_wh.adapters.repository.os.getenv")
    def test_employee_without_user_id_returns_none_user_id(self, mock_getenv, mock_xmlrpc):
        mock_getenv.side_effect = lambda key, default=None: {
            "ODOO_URL": "http://localhost:8069",
            "ODOO_DB": "testdb",
            "ODOO_ADMIN_LOGIN": "admin",
            "ODOO_ADMIN_PASSWORD": "admin"
        }.get(key, default)

        mock_common = MagicMock()
        mock_common.authenticate.return_value = 1

        mock_models = MagicMock()
        mock_models.execute_kw.return_value = [{
            "id": 10,
            "name": "No User",
            "pin": "0000",
            "work_email": "",
            "user_id": False
        }]

        mock_xmlrpc.ServerProxy.side_effect = [mock_common, mock_models]

        repo = OdooRepository(url="http://localhost:8069", db="testdb")
        result = repo.get_employee_by_pin("0000")

        assert result is not None
        assert result["employee_id"] == 10
        assert result["user_id"] is None
