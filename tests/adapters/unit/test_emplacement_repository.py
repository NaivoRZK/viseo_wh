import pytest
from unittest.mock import MagicMock, patch
from viseo_wh.adapters.repository import OdooRepository


BASE_ODOO_RAW = {
    "num_emplacement": "R01A0",
    "num_rack_id": [5, "R01"],
    "num_niveau": 0,
    "num_rangee": "A",
    "quantite": 0,
    "qrcode": None,
    "volume_occupe": 0.0,
    "volume_libre": 2.0,
    "charge_occupee": 0.0,
    "charge_libre": 50.0,
}


class TestCreateEmplacement:
    @patch("viseo_wh.adapters.repository.xmlrpc.client")
    @patch("viseo_wh.adapters.repository.os.getenv")
    def test_successful_create(self, mock_getenv, mock_xmlrpc):
        mock_getenv.side_effect = lambda k, d=None: {
            "ODOO_URL": "http://localhost:8069",
            "ODOO_DB": "testdb",
            "ODOO_ADMIN_LOGIN": "admin",
            "ODOO_ADMIN_PASSWORD": "admin",
        }.get(k, d)

        mock_common = MagicMock()
        mock_common.authenticate.return_value = 1

        mock_models = MagicMock()
        mock_models.execute_kw.side_effect = [
            42,
            [BASE_ODOO_RAW],
        ]

        mock_xmlrpc.ServerProxy.side_effect = [mock_common, mock_models]

        repo = OdooRepository(url="http://localhost:8069", db="testdb")
        result = repo.create_emplacement(
            num_emplacement="R01A0", num_rack_id=5,
            num_niveau=0, num_rangee="A",
        )

        assert result is not None
        assert result["num_emplacement"] == "R01A0"
        assert result["num_rack_id"] == 5
        assert result["num_niveau"] == 0
        assert result["num_rangee"] == "A"

        create_call = mock_models.execute_kw.call_args_list[0]
        assert create_call[0][3] == "stock.emplacement"
        assert create_call[0][4] == "create"

    @patch("viseo_wh.adapters.repository.xmlrpc.client")
    @patch("viseo_wh.adapters.repository.os.getenv")
    def test_create_failure_returns_none(self, mock_getenv, mock_xmlrpc):
        mock_getenv.side_effect = lambda k, d=None: {
            "ODOO_URL": "http://localhost:8069",
            "ODOO_DB": "testdb",
            "ODOO_ADMIN_LOGIN": "admin",
            "ODOO_ADMIN_PASSWORD": "admin",
        }.get(k, d)

        mock_common = MagicMock()
        mock_common.authenticate.return_value = 1

        mock_models = MagicMock()
        mock_models.execute_kw.side_effect = Exception("Odoo error")

        mock_xmlrpc.ServerProxy.side_effect = [mock_common, mock_models]

        repo = OdooRepository(url="http://localhost:8069", db="testdb")
        result = repo.create_emplacement(
            num_emplacement="R01A0", num_rack_id=5,
            num_niveau=0, num_rangee="A",
        )

        assert result is None


class TestGetEmplacement:
    @patch("viseo_wh.adapters.repository.xmlrpc.client")
    @patch("viseo_wh.adapters.repository.os.getenv")
    def test_successful_get(self, mock_getenv, mock_xmlrpc):
        mock_getenv.side_effect = lambda k, d=None: {
            "ODOO_URL": "http://localhost:8069",
            "ODOO_DB": "testdb",
            "ODOO_ADMIN_LOGIN": "admin",
            "ODOO_ADMIN_PASSWORD": "admin",
        }.get(k, d)

        mock_common = MagicMock()
        mock_common.authenticate.return_value = 1

        mock_models = MagicMock()
        mock_models.execute_kw.return_value = [BASE_ODOO_RAW]

        mock_xmlrpc.ServerProxy.side_effect = [mock_common, mock_models]

        repo = OdooRepository(url="http://localhost:8069", db="testdb")
        result = repo.get_emplacement(num_emplacement="R01A0")

        assert result is not None
        assert result["num_emplacement"] == "R01A0"
        assert result["num_rack_id"] == 5

        call = mock_models.execute_kw.call_args_list[0]
        assert call[0][3] == "stock.emplacement"
        assert call[0][4] == "search_read"

    @patch("viseo_wh.adapters.repository.xmlrpc.client")
    @patch("viseo_wh.adapters.repository.os.getenv")
    def test_not_found_returns_none(self, mock_getenv, mock_xmlrpc):
        mock_getenv.side_effect = lambda k, d=None: {
            "ODOO_URL": "http://localhost:8069",
            "ODOO_DB": "testdb",
            "ODOO_ADMIN_LOGIN": "admin",
            "ODOO_ADMIN_PASSWORD": "admin",
        }.get(k, d)

        mock_common = MagicMock()
        mock_common.authenticate.return_value = 1

        mock_models = MagicMock()
        mock_models.execute_kw.return_value = []

        mock_xmlrpc.ServerProxy.side_effect = [mock_common, mock_models]

        repo = OdooRepository(url="http://localhost:8069", db="testdb")
        result = repo.get_emplacement(num_emplacement="XXX")

        assert result is None


class TestSearchEmplacements:
    @patch("viseo_wh.adapters.repository.xmlrpc.client")
    @patch("viseo_wh.adapters.repository.os.getenv")
    def test_search_by_rack(self, mock_getenv, mock_xmlrpc):
        mock_getenv.side_effect = lambda k, d=None: {
            "ODOO_URL": "http://localhost:8069",
            "ODOO_DB": "testdb",
            "ODOO_ADMIN_LOGIN": "admin",
            "ODOO_ADMIN_PASSWORD": "admin",
        }.get(k, d)

        mock_common = MagicMock()
        mock_common.authenticate.return_value = 1

        mock_models = MagicMock()
        mock_models.execute_kw.return_value = [BASE_ODOO_RAW]

        mock_xmlrpc.ServerProxy.side_effect = [mock_common, mock_models]

        repo = OdooRepository(url="http://localhost:8069", db="testdb")
        results = repo.search_emplacements(num_rack_id=5)

        assert len(results) == 1
        assert results[0]["num_emplacement"] == "R01A0"

        domain_list = mock_models.execute_kw.call_args[0][5]
        assert ("num_rack_id", "=", 5) in domain_list[0]

    @patch("viseo_wh.adapters.repository.xmlrpc.client")
    @patch("viseo_wh.adapters.repository.os.getenv")
    def test_search_exception_returns_empty(self, mock_getenv, mock_xmlrpc):
        mock_getenv.side_effect = lambda k, d=None: {
            "ODOO_URL": "http://localhost:8069",
            "ODOO_DB": "testdb",
            "ODOO_ADMIN_LOGIN": "admin",
            "ODOO_ADMIN_PASSWORD": "admin",
        }.get(k, d)

        mock_common = MagicMock()
        mock_common.authenticate.side_effect = Exception("Error")

        mock_xmlrpc.ServerProxy.return_value = mock_common

        repo = OdooRepository(url="http://localhost:8069", db="testdb")
        results = repo.search_emplacements(num_emplacement="test")

        assert results == []


class TestUpdateEmplacement:
    @patch("viseo_wh.adapters.repository.xmlrpc.client")
    @patch("viseo_wh.adapters.repository.os.getenv")
    def test_successful_update(self, mock_getenv, mock_xmlrpc):
        mock_getenv.side_effect = lambda k, d=None: {
            "ODOO_URL": "http://localhost:8069",
            "ODOO_DB": "testdb",
            "ODOO_ADMIN_LOGIN": "admin",
            "ODOO_ADMIN_PASSWORD": "admin",
        }.get(k, d)

        mock_common = MagicMock()
        mock_common.authenticate.return_value = 1

        updated_raw = dict(BASE_ODOO_RAW, volume_occupe=1.0)
        mock_models = MagicMock()
        mock_models.execute_kw.side_effect = [
            [42],
            None,
            [updated_raw],
        ]

        mock_xmlrpc.ServerProxy.side_effect = [mock_common, mock_models]

        repo = OdooRepository(url="http://localhost:8069", db="testdb")
        result = repo.update_emplacement(
            num_emplacement="R01A0", volume_occupe=1.0,
        )

        assert result is not None
        assert result["volume_occupe"] == 1.0

        write_call = mock_models.execute_kw.call_args_list[1]
        assert write_call[0][3] == "stock.emplacement"
        assert write_call[0][4] == "write"

    @patch("viseo_wh.adapters.repository.xmlrpc.client")
    @patch("viseo_wh.adapters.repository.os.getenv")
    def test_not_found_returns_none(self, mock_getenv, mock_xmlrpc):
        mock_getenv.side_effect = lambda k, d=None: {
            "ODOO_URL": "http://localhost:8069",
            "ODOO_DB": "testdb",
            "ODOO_ADMIN_LOGIN": "admin",
            "ODOO_ADMIN_PASSWORD": "admin",
        }.get(k, d)

        mock_common = MagicMock()
        mock_common.authenticate.return_value = 1

        mock_models = MagicMock()
        mock_models.execute_kw.return_value = []

        mock_xmlrpc.ServerProxy.side_effect = [mock_common, mock_models]

        repo = OdooRepository(url="http://localhost:8069", db="testdb")
        result = repo.update_emplacement(num_emplacement="XXX", volume_occupe=1.0)

        assert result is None


class TestDeleteEmplacement:
    @patch("viseo_wh.adapters.repository.xmlrpc.client")
    @patch("viseo_wh.adapters.repository.os.getenv")
    def test_successful_delete(self, mock_getenv, mock_xmlrpc):
        mock_getenv.side_effect = lambda k, d=None: {
            "ODOO_URL": "http://localhost:8069",
            "ODOO_DB": "testdb",
            "ODOO_ADMIN_LOGIN": "admin",
            "ODOO_ADMIN_PASSWORD": "admin",
        }.get(k, d)

        mock_common = MagicMock()
        mock_common.authenticate.return_value = 1

        mock_models = MagicMock()
        mock_models.execute_kw.side_effect = [[42], None]

        mock_xmlrpc.ServerProxy.side_effect = [mock_common, mock_models]

        repo = OdooRepository(url="http://localhost:8069", db="testdb")
        result = repo.delete_emplacement(num_emplacement="R01A0")

        assert result is True
        unlink_call = mock_models.execute_kw.call_args_list[1]
        assert unlink_call[0][3] == "stock.emplacement"
        assert unlink_call[0][4] == "unlink"

    @patch("viseo_wh.adapters.repository.xmlrpc.client")
    @patch("viseo_wh.adapters.repository.os.getenv")
    def test_not_found_returns_false(self, mock_getenv, mock_xmlrpc):
        mock_getenv.side_effect = lambda k, d=None: {
            "ODOO_URL": "http://localhost:8069",
            "ODOO_DB": "testdb",
            "ODOO_ADMIN_LOGIN": "admin",
            "ODOO_ADMIN_PASSWORD": "admin",
        }.get(k, d)

        mock_common = MagicMock()
        mock_common.authenticate.return_value = 1

        mock_models = MagicMock()
        mock_models.execute_kw.return_value = []

        mock_xmlrpc.ServerProxy.side_effect = [mock_common, mock_models]

        repo = OdooRepository(url="http://localhost:8069", db="testdb")
        result = repo.delete_emplacement(num_emplacement="XXX")

        assert result is False


class TestUpdateEmplacementProperties:
    @patch("viseo_wh.adapters.repository.xmlrpc.client")
    @patch("viseo_wh.adapters.repository.os.getenv")
    def test_success(self, mock_getenv, mock_xmlrpc):
        mock_getenv.side_effect = lambda k, d=None: {
            "ODOO_URL": "http://localhost:8069",
            "ODOO_DB": "testdb",
            "ODOO_ADMIN_LOGIN": "admin",
            "ODOO_ADMIN_PASSWORD": "admin",
        }.get(k, d)

        mock_common = MagicMock()
        mock_common.authenticate.return_value = 1

        mock_models = MagicMock()
        mock_models.execute_kw.return_value = {"success": True}

        mock_xmlrpc.ServerProxy.side_effect = [mock_common, mock_models]

        repo = OdooRepository(url="http://localhost:8069", db="testdb")
        result = repo.update_emplacement_properties(num_emplacement="R01A0")

        assert result == {"success": True}

        call = mock_models.execute_kw.call_args_list[0]
        assert call[0][3] == "stock.emplacement"
        assert call[0][4] == "update_properties"

    @patch("viseo_wh.adapters.repository.xmlrpc.client")
    @patch("viseo_wh.adapters.repository.os.getenv")
    def test_failure_returns_none(self, mock_getenv, mock_xmlrpc):
        mock_getenv.side_effect = lambda k, d=None: {
            "ODOO_URL": "http://localhost:8069",
            "ODOO_DB": "testdb",
            "ODOO_ADMIN_LOGIN": "admin",
            "ODOO_ADMIN_PASSWORD": "admin",
        }.get(k, d)

        mock_common = MagicMock()
        mock_common.authenticate.return_value = 1

        mock_models = MagicMock()
        mock_models.execute_kw.side_effect = Exception("Error")

        mock_xmlrpc.ServerProxy.side_effect = [mock_common, mock_models]

        repo = OdooRepository(url="http://localhost:8069", db="testdb")
        result = repo.update_emplacement_properties(num_emplacement="R01A0")

        assert result is None
