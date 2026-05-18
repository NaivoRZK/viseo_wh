import pytest
from unittest.mock import MagicMock, patch
from viseo_wh.adapters.repository import OdooRepository


class TestCreateDepot:
    @patch("viseo_wh.adapters.repository.xmlrpc.client")
    @patch("viseo_wh.adapters.repository.os.getenv")
    def test_successful_create_depot(self, mock_getenv, mock_xmlrpc):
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
                "id": 42,
                "num_depot": 100,
                "nom_depot": "Entrepôt Test",
                "contenu_depot": "Contenu test",
                "usr": "jdoe",
            }],
        ]

        mock_xmlrpc.ServerProxy.side_effect = [mock_common, mock_models]

        repo = OdooRepository(url="http://localhost:8069", db="testdb")
        result = repo.create_depot(
            num_depot=100,
            nom_depot="Entrepôt Test",
            contenu_depot="Contenu test",
            usr="jdoe",
        )

        assert result is not None
        assert result["id"] == 42
        assert result["num_depot"] == 100
        assert result["nom_depot"] == "Entrepôt Test"
        assert result["contenu_depot"] == "Contenu test"
        assert result["usr"] == "jdoe"

        create_call = mock_models.execute_kw.call_args_list[0]
        assert create_call[0][3] == "depot.depot"
        assert create_call[0][4] == "create"

    @patch("viseo_wh.adapters.repository.xmlrpc.client")
    @patch("viseo_wh.adapters.repository.os.getenv")
    def test_create_depot_failure_returns_none(self, mock_getenv, mock_xmlrpc):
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
        result = repo.create_depot(
            num_depot=1, nom_depot="Test", contenu_depot="", usr="admin",
        )

        assert result is None

    @patch("viseo_wh.adapters.repository.xmlrpc.client")
    @patch("viseo_wh.adapters.repository.os.getenv")
    def test_create_depot_auth_failure_returns_none(self, mock_getenv, mock_xmlrpc):
        mock_getenv.side_effect = lambda key, default=None: {
            "ODOO_URL": "http://localhost:8069",
            "ODOO_DB": "testdb",
            "ODOO_ADMIN_LOGIN": "admin",
            "ODOO_ADMIN_PASSWORD": "admin",
        }.get(key, default)

        mock_common = MagicMock()
        mock_common.authenticate.return_value = False

        mock_xmlrpc.ServerProxy.return_value = mock_common

        repo = OdooRepository(url="http://localhost:8069", db="testdb")
        result = repo.create_depot(
            num_depot=1, nom_depot="Test", contenu_depot="", usr="admin",
        )

        assert result is None


class TestGetDepot:
    @patch("viseo_wh.adapters.repository.xmlrpc.client")
    @patch("viseo_wh.adapters.repository.os.getenv")
    def test_successful_get_depot(self, mock_getenv, mock_xmlrpc):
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
            "id": 42,
            "num_depot": 100,
            "nom_depot": "Entrepôt A",
            "contenu_depot": "Pièces",
            "usr": "jdoe",
        }]

        mock_xmlrpc.ServerProxy.side_effect = [mock_common, mock_models]

        repo = OdooRepository(url="http://localhost:8069", db="testdb")
        result = repo.get_depot(num_depot=100)

        assert result is not None
        assert result["id"] == 42
        assert result["num_depot"] == 100
        assert result["nom_depot"] == "Entrepôt A"

        search_call = mock_models.execute_kw.call_args_list[0]
        assert search_call[0][3] == "depot.depot"
        assert search_call[0][4] == "search_read"
        assert search_call[0][5] == [[("num_depot", "=", 100)]]

    @patch("viseo_wh.adapters.repository.xmlrpc.client")
    @patch("viseo_wh.adapters.repository.os.getenv")
    def test_get_depot_not_found_returns_none(self, mock_getenv, mock_xmlrpc):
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
        result = repo.get_depot(num_depot=999)

        assert result is None


class TestSearchDepots:
    @patch("viseo_wh.adapters.repository.xmlrpc.client")
    @patch("viseo_wh.adapters.repository.os.getenv")
    def test_search_by_nom(self, mock_getenv, mock_xmlrpc):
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
            {"id": 1, "num_depot": 1, "nom_depot": "Entrepôt A", "contenu_depot": "Pièces", "usr": "jdoe"},
        ]

        mock_xmlrpc.ServerProxy.side_effect = [mock_common, mock_models]

        repo = OdooRepository(url="http://localhost:8069", db="testdb")
        results = repo.search_depots(nom="Entrepôt")

        assert len(results) == 1
        assert results[0]["nom_depot"] == "Entrepôt A"

        call_args = mock_models.execute_kw.call_args
        domain_list = call_args[0][5]
        assert ("nom_depot", "ilike", "Entrepôt") in domain_list[0]

    @patch("viseo_wh.adapters.repository.xmlrpc.client")
    @patch("viseo_wh.adapters.repository.os.getenv")
    def test_search_by_usr(self, mock_getenv, mock_xmlrpc):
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
        results = repo.search_depots(usr="admin")

        assert results == []

        call_args = mock_models.execute_kw.call_args
        domain_list = call_args[0][5]
        assert ("usr", "=", "admin") in domain_list[0]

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
        results = repo.search_depots()

        assert results == []

        call_args = mock_models.execute_kw.call_args
        domain_list = call_args[0][5]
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
        results = repo.search_depots(nom="test")

        assert results == []


class TestUpdateDepot:
    @patch("viseo_wh.adapters.repository.xmlrpc.client")
    @patch("viseo_wh.adapters.repository.os.getenv")
    def test_successful_update_all_fields(self, mock_getenv, mock_xmlrpc):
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
                "id": 42,
                "num_depot": 100,
                "nom_depot": "Updated Name",
                "contenu_depot": "Updated Content",
                "usr": "newuser",
            }],
        ]

        mock_xmlrpc.ServerProxy.side_effect = [mock_common, mock_models]

        repo = OdooRepository(url="http://localhost:8069", db="testdb")
        result = repo.update_depot(
            num_depot=100,
            nom_depot="Updated Name",
            contenu_depot="Updated Content",
            usr="newuser",
        )

        assert result is not None
        assert result["id"] == 42
        assert result["nom_depot"] == "Updated Name"
        assert result["usr"] == "newuser"

        write_call = mock_models.execute_kw.call_args_list[1]
        assert write_call[0][3] == "depot.depot"
        assert write_call[0][4] == "write"

    @patch("viseo_wh.adapters.repository.xmlrpc.client")
    @patch("viseo_wh.adapters.repository.os.getenv")
    def test_update_partial_fields(self, mock_getenv, mock_xmlrpc):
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
                "id": 42,
                "num_depot": 100,
                "nom_depot": "Original",
                "contenu_depot": "",
                "usr": "jdoe",
            }],
        ]

        mock_xmlrpc.ServerProxy.side_effect = [mock_common, mock_models]

        repo = OdooRepository(url="http://localhost:8069", db="testdb")
        result = repo.update_depot(num_depot=100, nom_depot="Original")

        assert result is not None
        assert result["id"] == 42
        assert result["nom_depot"] == "Original"

    @patch("viseo_wh.adapters.repository.xmlrpc.client")
    @patch("viseo_wh.adapters.repository.os.getenv")
    def test_update_not_found_returns_none(self, mock_getenv, mock_xmlrpc):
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
        result = repo.update_depot(num_depot=999, nom_depot="Test")

        assert result is None


class TestDeleteDepot:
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
        mock_models.execute_kw.side_effect = [
            [42],
            None,
        ]

        mock_xmlrpc.ServerProxy.side_effect = [mock_common, mock_models]

        repo = OdooRepository(url="http://localhost:8069", db="testdb")
        result = repo.delete_depot(num_depot=100)

        assert result is True

        unlink_call = mock_models.execute_kw.call_args_list[1]
        assert unlink_call[0][3] == "depot.depot"
        assert unlink_call[0][4] == "unlink"

    @patch("viseo_wh.adapters.repository.xmlrpc.client")
    @patch("viseo_wh.adapters.repository.os.getenv")
    def test_delete_not_found_returns_false(self, mock_getenv, mock_xmlrpc):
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
        result = repo.delete_depot(num_depot=999)

        assert result is False

    @patch("viseo_wh.adapters.repository.xmlrpc.client")
    @patch("viseo_wh.adapters.repository.os.getenv")
    def test_delete_exception_returns_false(self, mock_getenv, mock_xmlrpc):
        mock_getenv.side_effect = lambda key, default=None: {
            "ODOO_URL": "http://localhost:8069",
            "ODOO_DB": "testdb",
            "ODOO_ADMIN_LOGIN": "admin",
            "ODOO_ADMIN_PASSWORD": "admin",
        }.get(key, default)

        mock_common = MagicMock()
        mock_common.authenticate.return_value = 1

        mock_models = MagicMock()
        mock_models.execute_kw.side_effect = Exception("Error")

        mock_xmlrpc.ServerProxy.side_effect = [mock_common, mock_models]

        repo = OdooRepository(url="http://localhost:8069", db="testdb")
        result = repo.delete_depot(num_depot=100)

        assert result is False
