import pytest
from unittest.mock import MagicMock, patch
from viseo_wh.adapters.repository import OdooRepository


class TestCreateRack:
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
                "num_rack": "R01",
                "num_couloir": [5, "Couloir A"],
                "num_rack_dans_couloir": 1,
                "nb_rangee": 3,
                "nb_niveau": 4,
                "charge_max": 500.0,
                "hauteur_case": 0.5,
                "largeur_case": 0.4,
                "profondeur_case": 0.3,
                "nb_cases": 12,
                "volume_case": 0.06,
                "charge_max_case": 41.67,
            }],
        ]

        mock_xmlrpc.ServerProxy.side_effect = [mock_common, mock_models]

        repo = OdooRepository(url="http://localhost:8069", db="testdb")
        result = repo.create_rack(
            num_rack="R01", num_couloir=5, num_rack_dans_couloir=1,
            nb_rangee=3, nb_niveau=4, charge_max=500.0,
            hauteur_case=0.5, largeur_case=0.4, profondeur_case=0.3,
        )

        assert result is not None
        assert result["num_rack"] == "R01"
        assert result["num_couloir"] == 5
        assert result["num_rack_dans_couloir"] == 1
        assert result["nb_rangee"] == 3
        assert result["nb_cases"] == 12
        assert result["volume_case"] == 0.06
        assert result["charge_max_case"] == 41.67

        create_call = mock_models.execute_kw.call_args_list[0]
        assert create_call[0][3] == "depot.rack"
        assert create_call[0][4] == "create"

    @patch("viseo_wh.adapters.repository.xmlrpc.client")
    @patch("viseo_wh.adapters.repository.os.getenv")
    def test_create_failure_returns_none(self, mock_getenv, mock_xmlrpc):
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
        result = repo.create_rack(
            num_rack="R01", num_couloir=5, num_rack_dans_couloir=1,
            nb_rangee=1, nb_niveau=1, charge_max=0.0,
            hauteur_case=0.0, largeur_case=0.0, profondeur_case=0.0,
        )

        assert result is None


class TestGetRack:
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
            "id": 42,
            "num_rack": "R01",
            "num_couloir": [5, "Couloir A"],
            "num_rack_dans_couloir": 1,
            "nb_rangee": 3,
            "nb_niveau": 4,
            "charge_max": 500.0,
            "hauteur_case": 0.5,
            "largeur_case": 0.4,
            "profondeur_case": 0.3,
            "nb_cases": 12,
            "volume_case": 0.06,
            "charge_max_case": 41.67,
        }]

        mock_xmlrpc.ServerProxy.side_effect = [mock_common, mock_models]

        repo = OdooRepository(url="http://localhost:8069", db="testdb")
        result = repo.get_rack(num_rack="R01")

        assert result is not None
        assert result["num_rack"] == "R01"
        assert result["num_couloir"] == 5
        assert result["id"] == 42

        call = mock_models.execute_kw.call_args_list[0]
        assert call[0][3] == "depot.rack"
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
        result = repo.get_rack(num_rack="XXX")

        assert result is None


class TestSearchRacks:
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
            {"num_rack": "R01", "num_couloir": [5, "Couloir"], "num_rack_dans_couloir": 1,
             "nb_rangee": 3, "nb_niveau": 4, "charge_max": 500.0,
             "hauteur_case": 0.5, "largeur_case": 0.4, "profondeur_case": 0.3,
             "nb_cases": 12, "volume_case": 0.06, "charge_max_case": 41.67},
        ]

        mock_xmlrpc.ServerProxy.side_effect = [mock_common, mock_models]

        repo = OdooRepository(url="http://localhost:8069", db="testdb")
        results = repo.search_racks(num_rack="R01")

        assert len(results) == 1
        assert results[0]["num_rack"] == "R01"

        domain_list = mock_models.execute_kw.call_args[0][5]
        assert ("num_rack", "ilike", "R01") in domain_list[0]

    @patch("viseo_wh.adapters.repository.xmlrpc.client")
    @patch("viseo_wh.adapters.repository.os.getenv")
    def test_search_by_couloir(self, mock_getenv, mock_xmlrpc):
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
        results = repo.search_racks(num_couloir=5)

        assert results == []

        domain_list = mock_models.execute_kw.call_args[0][5]
        assert ("num_couloir", "=", 5) in domain_list[0]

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
        results = repo.search_racks()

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
        results = repo.search_racks(num_rack="test")

        assert results == []


class TestUpdateRack:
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
                "num_rack": "R01",
                "num_couloir": [5, "Couloir A"],
                "num_rack_dans_couloir": 1,
                "nb_rangee": 4,
                "nb_niveau": 5,
                "charge_max": 600.0,
                "hauteur_case": 0.6,
                "largeur_case": 0.5,
                "profondeur_case": 0.4,
                "nb_cases": 20,
                "volume_case": 0.12,
                "charge_max_case": 30.0,
            }],
        ]

        mock_xmlrpc.ServerProxy.side_effect = [mock_common, mock_models]

        repo = OdooRepository(url="http://localhost:8069", db="testdb")
        result = repo.update_rack(
            num_rack="R01", nb_rangee=4, nb_niveau=5,
            charge_max=600.0, hauteur_case=0.6,
            largeur_case=0.5, profondeur_case=0.4,
        )

        assert result is not None
        assert result["nb_rangee"] == 4
        assert result["nb_niveau"] == 5
        assert result["charge_max_case"] == 30.0

        write_call = mock_models.execute_kw.call_args_list[1]
        assert write_call[0][3] == "depot.rack"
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
        result = repo.update_rack(num_rack="XXX", nb_rangee=4)

        assert result is None


class TestDeleteRack:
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
        result = repo.delete_rack(num_rack="R01")

        assert result is True
        unlink_call = mock_models.execute_kw.call_args_list[1]
        assert unlink_call[0][3] == "depot.rack"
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
        result = repo.delete_rack(num_rack="XXX")

        assert result is False


class TestGetRacksByCouloir:
    @patch("viseo_wh.adapters.repository.xmlrpc.client")
    @patch("viseo_wh.adapters.repository.os.getenv")
    def test_delegates_to_search_racks(self, mock_getenv, mock_xmlrpc):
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
        results = repo.get_racks_by_couloir(num_couloir=5)

        assert results == []


class TestGetNextRackNumber:
    @patch("viseo_wh.adapters.repository.xmlrpc.client")
    @patch("viseo_wh.adapters.repository.os.getenv")
    def test_first_rack_returns_1(self, mock_getenv, mock_xmlrpc):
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
        result = repo.get_next_rack_number(num_couloir=5)

        assert result == 1

    @patch("viseo_wh.adapters.repository.xmlrpc.client")
    @patch("viseo_wh.adapters.repository.os.getenv")
    def test_next_after_existing(self, mock_getenv, mock_xmlrpc):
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
            {"num_rack": "R01", "num_couloir": [5, "C"], "num_rack_dans_couloir": 1,
             "nb_rangee": 1, "nb_niveau": 1, "charge_max": 0.0,
             "hauteur_case": 0.0, "largeur_case": 0.0, "profondeur_case": 0.0,
             "nb_cases": 1, "volume_case": 0.0, "charge_max_case": 0.0},
            {"num_rack": "R02", "num_couloir": [5, "C"], "num_rack_dans_couloir": 2,
             "nb_rangee": 1, "nb_niveau": 1, "charge_max": 0.0,
             "hauteur_case": 0.0, "largeur_case": 0.0, "profondeur_case": 0.0,
             "nb_cases": 1, "volume_case": 0.0, "charge_max_case": 0.0},
        ]

        mock_xmlrpc.ServerProxy.side_effect = [mock_common, mock_models]

        repo = OdooRepository(url="http://localhost:8069", db="testdb")
        result = repo.get_next_rack_number(num_couloir=5)

        assert result == 3
