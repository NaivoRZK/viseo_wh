import pytest
from unittest.mock import MagicMock
from viseo_wh.service_layer.depot import create_depot, get_depot, search_depots, update_depot, delete_depot
from viseo_wh.domain import DepotDTO


class TestCreateDepot:
    def test_successful_creation(self):
        mock_repo = MagicMock()
        mock_repo.create_depot.return_value = {
            "id": 10, "num_depot": 1, "nom_depot": "Entrepôt A", "contenu_depot": "Pièces détachées", "usr": "jdoe",
        }

        depot = create_depot(
            num_depot=1, nom_depot="Entrepôt A", contenu_depot="Pièces détachées", usr="jdoe", repo=mock_repo,
        )

        assert depot.id == 10
        assert depot.num_depot == 1
        assert depot.nom_depot == "Entrepôt A"
        assert depot.contenu_depot == "Pièces détachées"
        assert depot.usr == "jdoe"
        mock_repo.create_depot.assert_called_once_with(
            num_depot=1, nom_depot="Entrepôt A", contenu_depot="Pièces détachées", usr="jdoe",
        )

    def test_empty_nom_depot_raises_exception(self):
        mock_repo = MagicMock()

        with pytest.raises(Exception, match="ne peut pas être vide"):
            create_depot(
                num_depot=1, nom_depot="", contenu_depot="contenu", usr="jdoe", repo=mock_repo,
            )
        mock_repo.create_depot.assert_not_called()

    def test_nom_depot_too_long_raises_exception(self):
        mock_repo = MagicMock()

        with pytest.raises(Exception, match="75 caractères"):
            create_depot(
                num_depot=1, nom_depot="A" * 76, contenu_depot="", usr="jdoe", repo=mock_repo,
            )
        mock_repo.create_depot.assert_not_called()

    def test_contenu_depot_too_long_raises_exception(self):
        mock_repo = MagicMock()

        with pytest.raises(Exception, match="175 caractères"):
            create_depot(
                num_depot=1, nom_depot="Entrepôt", contenu_depot="B" * 176, usr="jdoe", repo=mock_repo,
            )
        mock_repo.create_depot.assert_not_called()

    def test_negative_num_depot_raises_exception(self):
        mock_repo = MagicMock()

        with pytest.raises(Exception, match="entier positif"):
            create_depot(
                num_depot=-1, nom_depot="Entrepôt", contenu_depot="", usr="jdoe", repo=mock_repo,
            )
        mock_repo.create_depot.assert_not_called()

    def test_zero_num_depot_raises_exception(self):
        mock_repo = MagicMock()

        with pytest.raises(Exception, match="entier positif"):
            create_depot(
                num_depot=0, nom_depot="Entrepôt", contenu_depot="", usr="jdoe", repo=mock_repo,
            )
        mock_repo.create_depot.assert_not_called()

    def test_empty_usr_raises_exception(self):
        mock_repo = MagicMock()

        with pytest.raises(Exception, match="utilisateur est requis"):
            create_depot(
                num_depot=1, nom_depot="Entrepôt", contenu_depot="", usr="", repo=mock_repo,
            )
        mock_repo.create_depot.assert_not_called()


class TestGetDepot:
    def test_successful_get(self):
        mock_repo = MagicMock()
        mock_repo.get_depot.return_value = {
            "id": 10, "num_depot": 1, "nom_depot": "Entrepôt A", "contenu_depot": "Pièces", "usr": "jdoe",
        }

        depot = get_depot(num_depot=1, repo=mock_repo)

        assert depot.id == 10
        assert depot.num_depot == 1
        assert depot.nom_depot == "Entrepôt A"
        mock_repo.get_depot.assert_called_once_with(num_depot=1)

    def test_not_found_raises_exception(self):
        mock_repo = MagicMock()
        mock_repo.get_depot.return_value = None

        with pytest.raises(Exception, match="introuvable"):
            get_depot(num_depot=999, repo=mock_repo)


class TestSearchDepots:
    def test_search_by_nom(self):
        mock_repo = MagicMock()
        mock_repo.search_depots.return_value = [
            {"id": 10, "num_depot": 1, "nom_depot": "Entrepôt A", "contenu_depot": "Pièces", "usr": "jdoe"},
        ]

        results = search_depots(nom="Entrepôt", usr=None, repo=mock_repo)

        assert len(results) == 1
        assert results[0].id == 10
        assert results[0].nom_depot == "Entrepôt A"
        mock_repo.search_depots.assert_called_once_with(nom="Entrepôt", usr=None)

    def test_search_with_all_filters(self):
        mock_repo = MagicMock()
        mock_repo.search_depots.return_value = []

        results = search_depots(nom="Test", usr="admin", repo=mock_repo)

        assert results == []
        mock_repo.search_depots.assert_called_once_with(nom="Test", usr="admin")

    def test_search_no_params(self):
        mock_repo = MagicMock()
        mock_repo.search_depots.return_value = [
            {"id": 10, "num_depot": 1, "nom_depot": "A", "contenu_depot": "", "usr": "admin"},
        ]

        results = search_depots(nom=None, usr=None, repo=mock_repo)

        assert len(results) == 1
        mock_repo.search_depots.assert_called_once_with(nom=None, usr=None)

    def test_search_returns_multiple_depots(self):
        mock_repo = MagicMock()
        mock_repo.search_depots.return_value = [
            {"id": 1, "num_depot": 1, "nom_depot": "A", "contenu_depot": "", "usr": "admin"},
            {"id": 2, "num_depot": 2, "nom_depot": "B", "contenu_depot": "", "usr": "admin"},
        ]

        results = search_depots(nom=None, usr="admin", repo=mock_repo)

        assert len(results) == 2


class TestUpdateDepot:
    def test_successful_update(self):
        mock_repo = MagicMock()
        mock_repo.update_depot.return_value = {
            "id": 10, "num_depot": 1, "nom_depot": "Nouveau Nom", "contenu_depot": "Ancien contenu", "usr": "jdoe",
        }

        depot = update_depot(
            num_depot=1, nom_depot="Nouveau Nom", contenu_depot=None, usr=None, repo=mock_repo,
        )

        assert depot.id == 10
        assert depot.nom_depot == "Nouveau Nom"
        mock_repo.update_depot.assert_called_once_with(
            num_depot=1, nom_depot="Nouveau Nom", contenu_depot=None, usr=None,
        )

    def test_update_not_found_raises_exception(self):
        mock_repo = MagicMock()
        mock_repo.update_depot.return_value = None

        with pytest.raises(Exception, match="introuvable"):
            update_depot(num_depot=999, nom_depot="Test", contenu_depot=None, usr=None, repo=mock_repo)

    def test_update_nom_too_long_raises_exception(self):
        mock_repo = MagicMock()

        with pytest.raises(Exception, match="75 caractères"):
            update_depot(num_depot=1, nom_depot="A" * 76, contenu_depot=None, usr=None, repo=mock_repo)
        mock_repo.update_depot.assert_not_called()

    def test_update_contenu_too_long_raises_exception(self):
        mock_repo = MagicMock()

        with pytest.raises(Exception, match="175 caractères"):
            update_depot(num_depot=1, nom_depot=None, contenu_depot="B" * 176, usr=None, repo=mock_repo)
        mock_repo.update_depot.assert_not_called()


class TestDeleteDepot:
    def test_successful_delete(self):
        mock_repo = MagicMock()
        mock_repo.delete_depot.return_value = True

        delete_depot(num_depot=1, repo=mock_repo)

        mock_repo.delete_depot.assert_called_once_with(num_depot=1)

    def test_delete_not_found_raises_exception(self):
        mock_repo = MagicMock()
        mock_repo.delete_depot.return_value = False

        with pytest.raises(Exception, match="Impossible de supprimer"):
            delete_depot(num_depot=999, repo=mock_repo)
