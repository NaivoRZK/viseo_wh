import pytest
from unittest.mock import MagicMock, patch
from viseo_wh.adapters.repository import OdooRepository


class TestCreateCouloir:
    @patch("viseo_wh.adapters.repository.xmlrpc.client")
    @patch("viseo_wh.adapters.repository.os.getenv")
    def test_successful_create(self, mock_getenv, mock_xmlrpc):
        mock_getenv.side_effect = lambda key, default=None: {
            "ODOO_URL": "http://localhost:8069",
            "ODOO_DB": "testdb",
            "ODOO_ADMIN_LOGIN": "admin",
            "ODOO_ADMIN_PASSWORD": "admin",
        }.get(key, default)

        mock_common = MagicMock()
        mock_common.authenticate.return_value = 1

        mock_models = MagicMock()
        mock_models.execute_kw.side_effect = [
            42,
            [{
                "num_couloir": "C01",
                "nom_couloir": "A",
                "id_depot": [5, "Depot A"],
                "num_depot": "100",
            }],
        ]

        mock_xmlrpc.ServerProxy.side_effect = [mock_common, mock_models]

        repo = OdooRepository(url="http://localhost:8069", db="testdb")
        result = repo.create_couloir(
            num_couloir="C01", nom_couloir="A", id_depot=5, num_depot="100",
        )

        assert result is not None
        assert result["num_couloir"] == "C01"
        assert result["nom_couloir"] == "A"
        assert result["id_depot"] == 5
        assert result["num_depot"] == "100"

        create_call = mock_models.execute_kw.call_args_list[0]
        assert create_call[0][3] == "depot.couloir"
        assert create_call[0][4] == "create"

    @patch("viseo_wh.adapters.repository.xmlrpc.client")
    @patch("viseo_wh.adapters.repository.os.getenv")
    def test_create_without_depot(self, mock_getenv, mock_xmlrpc):
        mock_getenv.side_effect = lambda key, default=None: {
            "ODOO_URL": "http://localhost:8069",
            "ODOO_DB": "testdb",
            "ODOO_ADMIN_LOGIN": "admin",
            "ODOO_ADMIN_PASSWORD": "admin",
        }.get(key, default)

        mock_common = MagicMock()
        mock_common.authenticate.return_value = 1

        mock_models = MagicMock()
        mock_models.execute_kw.side_effect = [
            43,
            [{
                "num_couloir": "C02",
                "nom_couloir": "B",
                "id_depot": False,
                "num_depot": "",
            }],
        ]

        mock_xmlrpc.ServerProxy.side_effect = [mock_common, mock_models]

        repo = OdooRepository(url="http://localhost:8069", db="testdb")
        result = repo.create_couloir(
            num_couloir="C02", nom_couloir="B", id_depot=None, num_depot="",
        )

        assert result is not None
        assert result["id_depot"] is False
        assert result["num_depot"] == ""

    @patch("viseo_wh.adapters.repository.xmlrpc.client")
    @patch("viseo_wh.adapters.repository.os.getenv")
    def test_create_failure_raises_exception(self, mock_getenv, mock_xmlrpc):
        mock_getenv.side_effect = lambda key, default=None: {
            "ODOO_URL": "http://localhost:8069",
            "ODOO_DB": "testdb",
            "ODOO_ADMIN_LOGIN": "admin",
            "ODOO_ADMIN_PASSWORD": "admin",
        }.get(key, default)

        mock_common = MagicMock()
        mock_common.authenticate.return_value = 1

        mock_models = MagicMock()
        mock_models.execute_kw.side_effect = Exception("Odoo error")

        mock_xmlrpc.ServerProxy.side_effect = [mock_common, mock_models]

        repo = OdooRepository(url="http://localhost:8069", db="testdb")
        with pytest.raises(Exception, match="Odoo error"):
            repo.create_couloir(
                num_couloir="C01", nom_couloir="A", id_depot=None, num_depot="",
            )


class TestGetCouloir:
    @patch("viseo_wh.adapters.repository.xmlrpc.client")
    @patch("viseo_wh.adapters.repository.os.getenv")
    def test_successful_get(self, mock_getenv, mock_xmlrpc):
        mock_getenv.side_effect = lambda key, default=None: {
            "ODOO_URL": "http://localhost:8069",
            "ODOO_DB": "testdb",
            "ODOO_ADMIN_LOGIN": "admin",
            "ODOO_ADMIN_PASSWORD": "admin",
        }.get(key, default)

        mock_common = MagicMock()
        mock_common.authenticate.return_value = 1

        mock_models = MagicMock()
        mock_models.execute_kw.return_value = [{
            "num_couloir": "C01",
            "nom_couloir": "A",
            "id_depot": [5, "Depot A"],
            "num_depot": "100",
        }]

        mock_xmlrpc.ServerProxy.side_effect = [mock_common, mock_models]

        repo = OdooRepository(url="http://localhost:8069", db="testdb")
        result = repo.get_couloir(num_couloir="C01")

        assert result is not None
        assert result["num_couloir"] == "C01"
        assert result["id_depot"] == 5

        call = mock_models.execute_kw.call_args_list[0]
        assert call[0][3] == "depot.couloir"
        assert call[0][4] == "search_read"

    @patch("viseo_wh.adapters.repository.xmlrpc.client")
    @patch("viseo_wh.adapters.repository.os.getenv")
    def test_not_found_returns_none(self, mock_getenv, mock_xmlrpc):
        mock_getenv.side_effect = lambda key, default=None: {
            "ODOO_URL": "http://localhost:8069",
            "ODOO_DB": "testdb",
            "ODOO_ADMIN_LOGIN": "admin",
            "ODOO_ADMIN_PASSWORD": "admin",
        }.get(key, default)

        mock_common = MagicMock()
        mock_common.authenticate.return_value = 1

        mock_models = MagicMock()
        mock_models.execute_kw.return_value = []

        mock_xmlrpc.ServerProxy.side_effect = [mock_common, mock_models]

        repo = OdooRepository(url="http://localhost:8069", db="testdb")
        result = repo.get_couloir(num_couloir="XXX")

        assert result is None


class TestSearchCouloirs:
    @patch("viseo_wh.adapters.repository.xmlrpc.client")
    @patch("viseo_wh.adapters.repository.os.getenv")
    def test_search_by_num(self, mock_getenv, mock_xmlrpc):
        mock_getenv.side_effect = lambda key, default=None: {
            "ODOO_URL": "http://localhost:8069",
            "ODOO_DB": "testdb",
            "ODOO_ADMIN_LOGIN": "admin",
            "ODOO_ADMIN_PASSWORD": "admin",
        }.get(key, default)

        mock_common = MagicMock()
        mock_common.authenticate.return_value = 1

        mock_models = MagicMock()
        mock_models.execute_kw.return_value = [
            {"num_couloir": "C01", "nom_couloir": "A", "id_depot": [5, "Depot"], "num_depot": "100"},
        ]

        mock_xmlrpc.ServerProxy.side_effect = [mock_common, mock_models]

        repo = OdooRepository(url="http://localhost:8069", db="testdb")
        results = repo.search_couloirs(num_couloir="C01")

        assert len(results) == 1
        assert results[0]["num_couloir"] == "C01"

        domain_list = mock_models.execute_kw.call_args[0][5]
        assert ("num_couloir", "ilike", "C01") in domain_list[0]

    @patch("viseo_wh.adapters.repository.xmlrpc.client")
    @patch("viseo_wh.adapters.repository.os.getenv")
    def test_search_by_id_depot(self, mock_getenv, mock_xmlrpc):
        mock_getenv.side_effect = lambda key, default=None: {
            "ODOO_URL": "http://localhost:8069",
            "ODOO_DB": "testdb",
            "ODOO_ADMIN_LOGIN": "admin",
            "ODOO_ADMIN_PASSWORD": "admin",
        }.get(key, default)

        mock_common = MagicMock()
        mock_common.authenticate.return_value = 1

        mock_models = MagicMock()
        mock_models.execute_kw.return_value = []

        mock_xmlrpc.ServerProxy.side_effect = [mock_common, mock_models]

        repo = OdooRepository(url="http://localhost:8069", db="testdb")
        results = repo.search_couloirs(id_depot=5)

        assert results == []

        domain_list = mock_models.execute_kw.call_args[0][5]
        assert ("id_depot", "=", 5) in domain_list[0]

    @patch("viseo_wh.adapters.repository.xmlrpc.client")
    @patch("viseo_wh.adapters.repository.os.getenv")
    def test_search_no_filters(self, mock_getenv, mock_xmlrpc):
        mock_getenv.side_effect = lambda key, default=None: {
            "ODOO_URL": "http://localhost:8069",
            "ODOO_DB": "testdb",
            "ODOO_ADMIN_LOGIN": "admin",
            "ODOO_ADMIN_PASSWORD": "admin",
        }.get(key, default)

        mock_common = MagicMock()
        mock_common.authenticate.return_value = 1

        mock_models = MagicMock()
        mock_models.execute_kw.return_value = []

        mock_xmlrpc.ServerProxy.side_effect = [mock_common, mock_models]

        repo = OdooRepository(url="http://localhost:8069", db="testdb")
        results = repo.search_couloirs()

        assert results == []

        domain_list = mock_models.execute_kw.call_args[0][5]
        assert domain_list == [[]]

    @patch("viseo_wh.adapters.repository.xmlrpc.client")
    @patch("viseo_wh.adapters.repository.os.getenv")
    def test_search_exception_returns_empty_list(self, mock_getenv, mock_xmlrpc):
        mock_getenv.side_effect = lambda key, default=None: {
            "ODOO_URL": "http://localhost:8069",
            "ODOO_DB": "testdb",
            "ODOO_ADMIN_LOGIN": "admin",
            "ODOO_ADMIN_PASSWORD": "admin",
        }.get(key, default)

        mock_common = MagicMock()
        mock_common.authenticate.side_effect = Exception("Error")

        mock_xmlrpc.ServerProxy.return_value = mock_common

        repo = OdooRepository(url="http://localhost:8069", db="testdb")
        results = repo.search_couloirs(num_couloir="test")

        assert results == []


class TestUpdateCouloir:
    @patch("viseo_wh.adapters.repository.xmlrpc.client")
    @patch("viseo_wh.adapters.repository.os.getenv")
    def test_successful_update(self, mock_getenv, mock_xmlrpc):
        mock_getenv.side_effect = lambda key, default=None: {
            "ODOO_URL": "http://localhost:8069",
            "ODOO_DB": "testdb",
            "ODOO_ADMIN_LOGIN": "admin",
            "ODOO_ADMIN_PASSWORD": "admin",
        }.get(key, default)

        mock_common = MagicMock()
        mock_common.authenticate.return_value = 1

        mock_models = MagicMock()
        mock_models.execute_kw.side_effect = [
            [42],
            None,
            [{
                "num_couloir": "C01",
                "nom_couloir": "B",
                "id_depot": [10, "Depot B"],
                "num_depot": "200",
            }],
        ]

        mock_xmlrpc.ServerProxy.side_effect = [mock_common, mock_models]

        repo = OdooRepository(url="http://localhost:8069", db="testdb")
        result = repo.update_couloir(
            num_couloir="C01", nom_couloir="B", id_depot=10, num_depot="200",
        )

        assert result is not None
        assert result["nom_couloir"] == "B"
        assert result["id_depot"] == 10

        write_call = mock_models.execute_kw.call_args_list[1]
        assert write_call[0][3] == "depot.couloir"
        assert write_call[0][4] == "write"

    @patch("viseo_wh.adapters.repository.xmlrpc.client")
    @patch("viseo_wh.adapters.repository.os.getenv")
    def test_not_found_returns_none(self, mock_getenv, mock_xmlrpc):
        mock_getenv.side_effect = lambda key, default=None: {
            "ODOO_URL": "http://localhost:8069",
            "ODOO_DB": "testdb",
            "ODOO_ADMIN_LOGIN": "admin",
            "ODOO_ADMIN_PASSWORD": "admin",
        }.get(key, default)

        mock_common = MagicMock()
        mock_common.authenticate.return_value = 1

        mock_models = MagicMock()
        mock_models.execute_kw.return_value = []

        mock_xmlrpc.ServerProxy.side_effect = [mock_common, mock_models]

        repo = OdooRepository(url="http://localhost:8069", db="testdb")
        result = repo.update_couloir(num_couloir="XXX", nom_couloir="B")

        assert result is None


class TestDeleteCouloir:
    @patch("viseo_wh.adapters.repository.xmlrpc.client")
    @patch("viseo_wh.adapters.repository.os.getenv")
    def test_successful_delete(self, mock_getenv, mock_xmlrpc):
        mock_getenv.side_effect = lambda key, default=None: {
            "ODOO_URL": "http://localhost:8069",
            "ODOO_DB": "testdb",
            "ODOO_ADMIN_LOGIN": "admin",
            "ODOO_ADMIN_PASSWORD": "admin",
        }.get(key, default)

        mock_common = MagicMock()
        mock_common.authenticate.return_value = 1

        mock_models = MagicMock()
        mock_models.execute_kw.side_effect = [[42], None]

        mock_xmlrpc.ServerProxy.side_effect = [mock_common, mock_models]

        repo = OdooRepository(url="http://localhost:8069", db="testdb")
        result = repo.delete_couloir(num_couloir="C01")

        assert result is True
        unlink_call = mock_models.execute_kw.call_args_list[1]
        assert unlink_call[0][3] == "depot.couloir"
        assert unlink_call[0][4] == "unlink"

    @patch("viseo_wh.adapters.repository.xmlrpc.client")
    @patch("viseo_wh.adapters.repository.os.getenv")
    def test_not_found_returns_false(self, mock_getenv, mock_xmlrpc):
        mock_getenv.side_effect = lambda key, default=None: {
            "ODOO_URL": "http://localhost:8069",
            "ODOO_DB": "testdb",
            "ODOO_ADMIN_LOGIN": "admin",
            "ODOO_ADMIN_PASSWORD": "admin",
        }.get(key, default)

        mock_common = MagicMock()
        mock_common.authenticate.return_value = 1

        mock_models = MagicMock()
        mock_models.execute_kw.return_value = []

        mock_xmlrpc.ServerProxy.side_effect = [mock_common, mock_models]

        repo = OdooRepository(url="http://localhost:8069", db="testdb")
        result = repo.delete_couloir(num_couloir="XXX")

        assert result is False
