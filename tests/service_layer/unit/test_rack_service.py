import pytest
from unittest.mock import MagicMock
from viseo_wh.service_layer.rack import (
    create_rack, get_rack, search_racks,
    update_rack, delete_rack, get_racks_by_couloir,
)
from viseo_wh.domain import RackDTO


class TestCreateRack:
    def test_successful_creation(self):
        mock_repo = MagicMock()
        mock_repo.create_rack.return_value = {
            "num_rack": "R01",
            "num_couloir": 5,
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
        }

        rack = create_rack(
            num_rack="R01", num_couloir=5, num_rack_dans_couloir=1,
            nb_rangee=3, nb_niveau=4, charge_max=500.0,
            hauteur_case=0.5, largeur_case=0.4, profondeur_case=0.3,
            repo=mock_repo,
        )

        assert rack.num_rack == "R01"
        assert rack.num_couloir == 5
        assert rack.nb_rangee == 3
        assert rack.nb_cases == 12
        assert rack.charge_max_case == 41.67
        mock_repo.create_rack.assert_called_once_with(
            num_rack="R01", num_couloir=5, num_rack_dans_couloir=1,
            nb_rangee=3, nb_niveau=4, charge_max=500.0,
            hauteur_case=0.5, largeur_case=0.4, profondeur_case=0.3,
        )

    def test_empty_num_rack_raises_exception(self):
        mock_repo = MagicMock()
        with pytest.raises(Exception, match="ne peut pas être vide"):
            create_rack(
                num_rack="", num_couloir=None, num_rack_dans_couloir=1,
                nb_rangee=1, nb_niveau=1, charge_max=0.0,
                hauteur_case=0.0, largeur_case=0.0, profondeur_case=0.0,
                repo=mock_repo,
            )
        mock_repo.create_rack.assert_not_called()

    def test_invalid_nb_rangee_raises_exception(self):
        mock_repo = MagicMock()
        with pytest.raises(Exception, match="au moins 1"):
            create_rack(
                num_rack="R01", num_couloir=None, num_rack_dans_couloir=1,
                nb_rangee=0, nb_niveau=1, charge_max=0.0,
                hauteur_case=0.0, largeur_case=0.0, profondeur_case=0.0,
                repo=mock_repo,
            )
        mock_repo.create_rack.assert_not_called()

    def test_invalid_nb_niveau_raises_exception(self):
        mock_repo = MagicMock()
        with pytest.raises(Exception, match="au moins 1"):
            create_rack(
                num_rack="R01", num_couloir=None, num_rack_dans_couloir=1,
                nb_rangee=1, nb_niveau=0, charge_max=0.0,
                hauteur_case=0.0, largeur_case=0.0, profondeur_case=0.0,
                repo=mock_repo,
            )
        mock_repo.create_rack.assert_not_called()

    def test_negative_charge_max_raises_exception(self):
        mock_repo = MagicMock()
        with pytest.raises(Exception, match="ne peut pas être négative"):
            create_rack(
                num_rack="R01", num_couloir=None, num_rack_dans_couloir=1,
                nb_rangee=1, nb_niveau=1, charge_max=-1.0,
                hauteur_case=0.0, largeur_case=0.0, profondeur_case=0.0,
                repo=mock_repo,
            )
        mock_repo.create_rack.assert_not_called()


class TestGetRack:
    def test_successful_get(self):
        mock_repo = MagicMock()
        mock_repo.get_rack.return_value = {
            "num_rack": "R01",
            "num_couloir": 5,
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
        }

        rack = get_rack(num_rack="R01", repo=mock_repo)

        assert rack.num_rack == "R01"
        assert rack.nb_cases == 12
        mock_repo.get_rack.assert_called_once_with(num_rack="R01")

    def test_not_found_raises_exception(self):
        mock_repo = MagicMock()
        mock_repo.get_rack.return_value = None

        with pytest.raises(Exception, match="introuvable"):
            get_rack(num_rack="XXX", repo=mock_repo)


class TestSearchRacks:
    def test_search_by_num(self):
        mock_repo = MagicMock()
        mock_repo.search_racks.return_value = [
            {
                "num_rack": "R01", "num_couloir": 5, "num_rack_dans_couloir": 1,
                "nb_rangee": 3, "nb_niveau": 4, "charge_max": 500.0,
                "hauteur_case": 0.5, "largeur_case": 0.4, "profondeur_case": 0.3,
                "nb_cases": 12, "volume_case": 0.06, "charge_max_case": 41.67,
            },
        ]

        results = search_racks(num_rack="R01", num_couloir=None, num_rack_dans_couloir=None, repo=mock_repo)

        assert len(results) == 1
        assert results[0].num_rack == "R01"
        mock_repo.search_racks.assert_called_once_with(
            num_rack="R01", num_couloir=None, num_rack_dans_couloir=None,
        )

    def test_search_by_couloir(self):
        mock_repo = MagicMock()
        mock_repo.search_racks.return_value = []

        results = search_racks(num_rack=None, num_couloir=5, num_rack_dans_couloir=None, repo=mock_repo)

        assert results == []
        mock_repo.search_racks.assert_called_once_with(
            num_rack=None, num_couloir=5, num_rack_dans_couloir=None,
        )

    def test_search_no_params(self):
        mock_repo = MagicMock()
        mock_repo.search_racks.return_value = []

        results = search_racks(num_rack=None, num_couloir=None, num_rack_dans_couloir=None, repo=mock_repo)

        assert results == []
        mock_repo.search_racks.assert_called_once_with(
            num_rack=None, num_couloir=None, num_rack_dans_couloir=None,
        )


class TestUpdateRack:
    def test_successful_update(self):
        mock_repo = MagicMock()
        mock_repo.update_rack.return_value = {
            "num_rack": "R01",
            "num_couloir": 5,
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
        }

        rack = update_rack(
            num_rack="R01", nb_rangee=4, nb_niveau=5,
            charge_max=600.0, hauteur_case=0.6,
            largeur_case=0.5, profondeur_case=0.4,
            repo=mock_repo,
        )

        assert rack.nb_rangee == 4
        assert rack.charge_max_case == 30.0
        mock_repo.update_rack.assert_called_once_with(
            num_rack="R01", nb_rangee=4, nb_niveau=5,
            charge_max=600.0, hauteur_case=0.6,
            largeur_case=0.5, profondeur_case=0.4,
        )

    def test_update_not_found_raises_exception(self):
        mock_repo = MagicMock()
        mock_repo.update_rack.return_value = None

        with pytest.raises(Exception, match="introuvable"):
            update_rack(
                num_rack="XXX", nb_rangee=None, nb_niveau=None,
                charge_max=None, hauteur_case=None,
                largeur_case=None, profondeur_case=None,
                repo=mock_repo,
            )

    def test_update_invalid_nb_rangee_raises_exception(self):
        mock_repo = MagicMock()
        with pytest.raises(Exception, match="au moins 1"):
            update_rack(
                num_rack="R01", nb_rangee=0, nb_niveau=None,
                charge_max=None, hauteur_case=None,
                largeur_case=None, profondeur_case=None,
                repo=mock_repo,
            )
        mock_repo.update_rack.assert_not_called()


class TestDeleteRack:
    def test_successful_delete(self):
        mock_repo = MagicMock()
        mock_repo.delete_rack.return_value = True

        delete_rack(num_rack="R01", repo=mock_repo)

        mock_repo.delete_rack.assert_called_once_with(num_rack="R01")

    def test_delete_not_found_raises_exception(self):
        mock_repo = MagicMock()
        mock_repo.delete_rack.return_value = False

        with pytest.raises(Exception, match="Impossible de supprimer"):
            delete_rack(num_rack="XXX", repo=mock_repo)


class TestGetRacksByCouloir:
    def test_successful(self):
        mock_repo = MagicMock()
        mock_repo.get_racks_by_couloir.return_value = [
            {
                "num_rack": "R01", "num_couloir": 5, "num_rack_dans_couloir": 1,
                "nb_rangee": 3, "nb_niveau": 4, "charge_max": 500.0,
                "hauteur_case": 0.5, "largeur_case": 0.4, "profondeur_case": 0.3,
                "nb_cases": 12, "volume_case": 0.06, "charge_max_case": 41.67,
            },
        ]

        results = get_racks_by_couloir(num_couloir=5, repo=mock_repo)

        assert len(results) == 1
        assert results[0].num_rack == "R01"
        assert results[0].num_couloir == 5
        mock_repo.get_racks_by_couloir.assert_called_once_with(num_couloir=5)

    def test_empty(self):
        mock_repo = MagicMock()
        mock_repo.get_racks_by_couloir.return_value = []

        results = get_racks_by_couloir(num_couloir=99, repo=mock_repo)

        assert results == []
