import pytest
from unittest.mock import MagicMock
from viseo_wh.service_layer.couloir import create_couloir, get_couloir, search_couloirs, update_couloir, delete_couloir, create_multiple_couloirs
from viseo_wh.domain import CouloirDTO


class TestCreateCouloir:
    def test_successful_creation(self):
        mock_repo = MagicMock()
        mock_repo.create_couloir.return_value = {
            "num_couloir": "C01",
            "nom_couloir": "A",
            "id_depot": 5,
            "num_depot": "100",
        }

        couloir = create_couloir(
            num_couloir="C01",
            nom_couloir="A",
            id_depot=5,
            num_depot="100",
            repo=mock_repo,
        )

        assert couloir.num_couloir == "C01"
        assert couloir.nom_couloir == "A"
        assert couloir.id_depot == 5
        assert couloir.num_depot == "100"
        mock_repo.create_couloir.assert_called_once_with(
            num_couloir="C01", nom_couloir="A", id_depot=5, num_depot="100",
        )

    def test_empty_num_couloir_raises_exception(self):
        mock_repo = MagicMock()

        with pytest.raises(Exception, match="ne peut pas être vide"):
            create_couloir(
                num_couloir="", nom_couloir="A", id_depot=None, num_depot="", repo=mock_repo,
            )
        mock_repo.create_couloir.assert_not_called()

    def test_num_couloir_too_long_raises_exception(self):
        mock_repo = MagicMock()

        with pytest.raises(Exception, match="10 caractères"):
            create_couloir(
                num_couloir="C" * 11, nom_couloir="A", id_depot=None, num_depot="", repo=mock_repo,
            )
        mock_repo.create_couloir.assert_not_called()

    def test_empty_nom_couloir_raises_exception(self):
        mock_repo = MagicMock()

        with pytest.raises(Exception, match="ne peut pas être vide"):
            create_couloir(
                num_couloir="C01", nom_couloir="", id_depot=None, num_depot="", repo=mock_repo,
            )
        mock_repo.create_couloir.assert_not_called()

    def test_nom_couloir_too_long_raises_exception(self):
        mock_repo = MagicMock()

        with pytest.raises(Exception, match="50 caractères"):
            create_couloir(
                num_couloir="C01", nom_couloir="A" * 51, id_depot=None, num_depot="", repo=mock_repo,
            )
        mock_repo.create_couloir.assert_not_called()


class TestGetCouloir:
    def test_successful_get(self):
        mock_repo = MagicMock()
        mock_repo.get_couloir.return_value = {
            "num_couloir": "C01", "nom_couloir": "A", "id_depot": 5, "num_depot": "100",
        }

        couloir = get_couloir(num_couloir="C01", repo=mock_repo)

        assert couloir.num_couloir == "C01"
        assert couloir.nom_couloir == "A"
        mock_repo.get_couloir.assert_called_once_with(num_couloir="C01")

    def test_not_found_raises_exception(self):
        mock_repo = MagicMock()
        mock_repo.get_couloir.return_value = None

        with pytest.raises(Exception, match="introuvable"):
            get_couloir(num_couloir="XXX", repo=mock_repo)


class TestSearchCouloirs:
    def test_search_by_num(self):
        mock_repo = MagicMock()
        mock_repo.search_couloirs.return_value = [
            {"num_couloir": "C01", "nom_couloir": "A", "id_depot": 5, "num_depot": "100"},
        ]

        results = search_couloirs(num_couloir="C01", nom_couloir=None, id_depot=None, repo=mock_repo)

        assert len(results) == 1
        assert results[0].num_couloir == "C01"
        mock_repo.search_couloirs.assert_called_once_with(num_couloir="C01", nom_couloir=None, id_depot=None)

    def test_search_all_filters(self):
        mock_repo = MagicMock()
        mock_repo.search_couloirs.return_value = []

        results = search_couloirs(num_couloir="C", nom_couloir="A", id_depot=5, repo=mock_repo)

        assert results == []
        mock_repo.search_couloirs.assert_called_once_with(num_couloir="C", nom_couloir="A", id_depot=5)

    def test_search_no_params(self):
        mock_repo = MagicMock()
        mock_repo.search_couloirs.return_value = []

        results = search_couloirs(num_couloir=None, nom_couloir=None, id_depot=None, repo=mock_repo)

        assert results == []
        mock_repo.search_couloirs.assert_called_once_with(num_couloir=None, nom_couloir=None, id_depot=None)


class TestUpdateCouloir:
    def test_successful_update(self):
        mock_repo = MagicMock()
        mock_repo.update_couloir.return_value = {
            "num_couloir": "C01", "nom_couloir": "B", "id_depot": 10, "num_depot": "200",
        }

        couloir = update_couloir(
            num_couloir="C01", nom_couloir="B", id_depot=10, num_depot="200", repo=mock_repo,
        )

        assert couloir.nom_couloir == "B"
        assert couloir.id_depot == 10
        mock_repo.update_couloir.assert_called_once_with(
            num_couloir="C01", nom_couloir="B", id_depot=10, num_depot="200",
        )

    def test_update_not_found_raises_exception(self):
        mock_repo = MagicMock()
        mock_repo.update_couloir.return_value = None

        with pytest.raises(Exception, match="introuvable"):
            update_couloir(num_couloir="XXX", nom_couloir="B", id_depot=None, num_depot=None, repo=mock_repo)

    def test_update_nom_too_long_raises_exception(self):
        mock_repo = MagicMock()

        with pytest.raises(Exception, match="50 caractères"):
            update_couloir(num_couloir="C01", nom_couloir="A" * 51, id_depot=None, num_depot=None, repo=mock_repo)
        mock_repo.update_couloir.assert_not_called()


class TestDeleteCouloir:
    def test_successful_delete(self):
        mock_repo = MagicMock()
        mock_repo.delete_couloir.return_value = True

        delete_couloir(num_couloir="C01", repo=mock_repo)

        mock_repo.delete_couloir.assert_called_once_with(num_couloir="C01")

    def test_delete_not_found_raises_exception(self):
        mock_repo = MagicMock()
        mock_repo.delete_couloir.return_value = False

        with pytest.raises(Exception, match="Impossible de supprimer"):
            delete_couloir(num_couloir="XXX", repo=mock_repo)


class TestCreateMultipleCouloirs:
    def test_nombre_inferieur_a_1_raise(self):
        mock_repo = MagicMock()
        with pytest.raises(Exception, match="au moins 1"):
            create_multiple_couloirs(id_depot=1, nombre=0, repo=mock_repo)

    def test_nombre_superieur_a_100_raise(self):
        mock_repo = MagicMock()
        with pytest.raises(Exception, match="pas dépasser 100"):
            create_multiple_couloirs(id_depot=1, nombre=101, repo=mock_repo)

    def test_depot_introuvable_raise(self):
        mock_repo = MagicMock()
        mock_repo.get_depot_by_id.return_value = None
        with pytest.raises(Exception, match="Dépôt introuvable"):
            create_multiple_couloirs(id_depot=999, nombre=3, repo=mock_repo)

    def test_generer_3_couloirs_sans_existant(self):
        mock_repo = MagicMock()
        mock_repo.get_depot_by_id.return_value = {"num_depot": 22}
        mock_repo.search_couloirs.return_value = []
        mock_repo.create_couloirs_batch.return_value = [
            {"num_couloir": "22A", "nom_couloir": "A", "id_depot": 1, "num_depot": "22"},
            {"num_couloir": "22B", "nom_couloir": "B", "id_depot": 1, "num_depot": "22"},
            {"num_couloir": "22C", "nom_couloir": "C", "id_depot": 1, "num_depot": "22"},
        ]

        result = create_multiple_couloirs(id_depot=1, nombre=3, repo=mock_repo)

        assert len(result) == 3
        assert result[0].num_couloir == "22A"
        assert result[0].nom_couloir == "A"
        assert result[1].num_couloir == "22B"
        assert result[1].nom_couloir == "B"
        assert result[2].num_couloir == "22C"
        assert result[2].nom_couloir == "C"
        mock_repo.create_couloirs_batch.assert_called_once()

    def test_generer_2_couloirs_avec_existant_ancien_format(self):
        mock_repo = MagicMock()
        mock_repo.get_depot_by_id.return_value = {"num_depot": 22}
        mock_repo.search_couloirs.return_value = [
            {"num_couloir": "22A", "nom_couloir": "A", "id_depot": 1, "num_depot": "22"},
        ]
        mock_repo.create_couloirs_batch.return_value = [
            {"num_couloir": "22B", "nom_couloir": "B", "id_depot": 1, "num_depot": "22"},
            {"num_couloir": "22C", "nom_couloir": "C", "id_depot": 1, "num_depot": "22"},
        ]

        result = create_multiple_couloirs(id_depot=1, nombre=2, repo=mock_repo)

        assert len(result) == 2
        assert result[0].num_couloir == "22B"
        assert result[0].nom_couloir == "B"
        assert result[1].num_couloir == "22C"
        assert result[1].nom_couloir == "C"

    def test_generer_2_couloirs_avec_existant_nouveau_format(self):
        mock_repo = MagicMock()
        mock_repo.get_depot_by_id.return_value = {"num_depot": 22}
        mock_repo.search_couloirs.return_value = [
            {"num_couloir": "22A", "nom_couloir": "Couloir A", "id_depot": 1, "num_depot": "22"},
        ]
        mock_repo.create_couloirs_batch.return_value = [
            {"num_couloir": "22B", "nom_couloir": "B", "id_depot": 1, "num_depot": "22"},
            {"num_couloir": "22C", "nom_couloir": "C", "id_depot": 1, "num_depot": "22"},
        ]

        result = create_multiple_couloirs(id_depot=1, nombre=2, repo=mock_repo)

        assert len(result) == 2
        assert result[0].num_couloir == "22B"
        assert result[0].nom_couloir == "B"
        assert result[1].num_couloir == "22C"
        assert result[1].nom_couloir == "C"

    def test_create_couloir_appele_avec_bons_parametres(self):
        mock_repo = MagicMock()
        mock_repo.get_depot_by_id.return_value = {"num_depot": 22}
        mock_repo.search_couloirs.return_value = []
        mock_repo.create_couloirs_batch.return_value = [
            {"num_couloir": "22A", "nom_couloir": "A", "id_depot": 1, "num_depot": "22"},
            {"num_couloir": "22B", "nom_couloir": "B", "id_depot": 1, "num_depot": "22"},
        ]

        create_multiple_couloirs(id_depot=1, nombre=2, repo=mock_repo)

        mock_repo.create_couloirs_batch.assert_called_once_with([
            {"num_couloir": "22A", "nom_couloir": "A", "id_depot": 1, "num_depot": "22"},
            {"num_couloir": "22B", "nom_couloir": "B", "id_depot": 1, "num_depot": "22"},
        ])

    def test_generer_avec_existant_format_coulo_existant(self):
        mock_repo = MagicMock()
        mock_repo.get_depot_by_id.return_value = {"num_depot": 12}
        mock_repo.search_couloirs.return_value = [
            {"num_couloir": "12A", "nom_couloir": "Coulo", "id_depot": 6, "num_depot": "12"},
            {"num_couloir": "12B", "nom_couloir": "Coulo", "id_depot": 6, "num_depot": "12"},
            {"num_couloir": "12C", "nom_couloir": "Coulo", "id_depot": 6, "num_depot": "12"},
        ]
        mock_repo.create_couloirs_batch.return_value = [
            {"num_couloir": "12D", "nom_couloir": "D", "id_depot": 6, "num_depot": "12"},
        ]

        result = create_multiple_couloirs(id_depot=6, nombre=1, repo=mock_repo)

        assert len(result) == 1
        assert result[0].num_couloir == "12D"
        assert result[0].nom_couloir == "D"
