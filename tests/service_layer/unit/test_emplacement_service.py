import pytest
from unittest.mock import MagicMock, patch
from viseo_wh.service_layer.emplacement import (
    create_emplacement, get_emplacement, search_emplacements,
    update_emplacement, delete_emplacement,
    get_emplacements_by_rack, generate_emplacements_for_rack,
    update_emplacement_properties,
    generate_emplacement_qrcode_pdf,
)
from viseo_wh.domain import EmplacementDTO


BASE_EMP = {
    "num_emplacement": "R01A0",
    "num_rack_id": 5,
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
    def test_successful_creation(self):
        mock_repo = MagicMock()
        mock_repo.create_emplacement.return_value = BASE_EMP

        e = create_emplacement(
            num_emplacement="R01A0", num_rack_id=5,
            num_niveau=0, num_rangee="A", repo=mock_repo,
        )

        assert e.num_emplacement == "R01A0"
        assert e.num_rack_id == 5
        assert e.num_niveau == 0
        assert e.num_rangee == "A"
        mock_repo.create_emplacement.assert_called_once_with(
            num_emplacement="R01A0", num_rack_id=5,
            num_niveau=0, num_rangee="A",
        )

    def test_empty_num_raises_exception(self):
        mock_repo = MagicMock()
        with pytest.raises(Exception, match="ne peut pas être vide"):
            create_emplacement(
                num_emplacement="", num_rack_id=None,
                num_niveau=0, num_rangee="A", repo=mock_repo,
            )
        mock_repo.create_emplacement.assert_not_called()

    def test_invalid_rangee_raises_exception(self):
        mock_repo = MagicMock()
        with pytest.raises(Exception, match="seul caractère"):
            create_emplacement(
                num_emplacement="E01", num_rack_id=None,
                num_niveau=0, num_rangee="AB", repo=mock_repo,
            )
        mock_repo.create_emplacement.assert_not_called()

    def test_negative_niveau_raises_exception(self):
        mock_repo = MagicMock()
        with pytest.raises(Exception, match="négatif"):
            create_emplacement(
                num_emplacement="E01", num_rack_id=None,
                num_niveau=-1, num_rangee="A", repo=mock_repo,
            )
        mock_repo.create_emplacement.assert_not_called()


class TestGetEmplacement:
    def test_successful_get(self):
        mock_repo = MagicMock()
        mock_repo.get_emplacement.return_value = BASE_EMP

        e = get_emplacement(num_emplacement="R01A0", repo=mock_repo)

        assert e.num_emplacement == "R01A0"
        assert e.volume_libre == 2.0
        mock_repo.get_emplacement.assert_called_once_with(num_emplacement="R01A0")

    def test_not_found_raises_exception(self):
        mock_repo = MagicMock()
        mock_repo.get_emplacement.return_value = None

        with pytest.raises(Exception, match="introuvable"):
            get_emplacement(num_emplacement="XXX", repo=mock_repo)


class TestSearchEmplacements:
    def test_search_by_rack(self):
        mock_repo = MagicMock()
        mock_repo.search_emplacements.return_value = [BASE_EMP]

        results = search_emplacements(num_rack_id=5, repo=mock_repo)

        assert len(results) == 1
        assert results[0].num_emplacement == "R01A0"
        mock_repo.search_emplacements.assert_called_once_with(
            num_emplacement=None, num_rack_id=5,
        )


class TestUpdateEmplacement:
    def test_successful_update(self):
        mock_repo = MagicMock()
        updated = dict(BASE_EMP, volume_occupe=1.0, charge_occupee=20.0)
        mock_repo.update_emplacement.return_value = updated

        e = update_emplacement(
            num_emplacement="R01A0",
            volume_occupe=1.0, charge_occupee=20.0,
            repo=mock_repo,
        )

        assert e.volume_occupe == 1.0
        assert e.charge_occupee == 20.0

    def test_not_found_raises_exception(self):
        mock_repo = MagicMock()
        mock_repo.update_emplacement.return_value = None

        with pytest.raises(Exception, match="introuvable"):
            update_emplacement(num_emplacement="XXX", repo=mock_repo)


class TestDeleteEmplacement:
    def test_successful_delete(self):
        mock_repo = MagicMock()
        mock_repo.delete_emplacement.return_value = True

        delete_emplacement(num_emplacement="R01A0", repo=mock_repo)

        mock_repo.delete_emplacement.assert_called_once_with(num_emplacement="R01A0")

    def test_not_found_raises_exception(self):
        mock_repo = MagicMock()
        mock_repo.delete_emplacement.return_value = False

        with pytest.raises(Exception, match="Impossible de supprimer"):
            delete_emplacement(num_emplacement="XXX", repo=mock_repo)


class TestGetEmplacementsByRack:
    def test_successful(self):
        mock_repo = MagicMock()
        mock_repo.get_emplacements_by_rack.return_value = [BASE_EMP]

        results = get_emplacements_by_rack(num_rack_id=5, repo=mock_repo)

        assert len(results) == 1
        assert results[0].num_rack_id == 5


class TestGenerateEmplacementsForRack:
    @patch("viseo_wh.service_layer.emplacement.emplacement_service._generate_qr_base64")
    def test_successful_generation(self, mock_qr):
        mock_qr.return_value = "base64qrdata"
        mock_repo = MagicMock()
        mock_repo.get_rack.return_value = {
            "id": 5, "nb_rangee": 2, "nb_niveau": 3,
            "num_rack": "R01", "num_couloir": 1, "num_rack_dans_couloir": 1,
            "charge_max": 500.0, "hauteur_case": 0.5, "largeur_case": 0.4,
            "profondeur_case": 0.3, "nb_cases": 6, "volume_case": 0.06,
            "charge_max_case": 83.33,
        }
        mock_repo.create_emplacement.side_effect = [
            {**BASE_EMP, "num_emplacement": f"R01{chr(65+i)}{j}"}
            for i in range(2) for j in range(3)
        ]

        results = generate_emplacements_for_rack(num_rack="R01", repo=mock_repo)

        assert len(results) == 6
        assert results[0]["num_emplacement"] == "R01A0"
        assert results[0]["qr_code_base64"] == "base64qrdata"
        assert results[5]["num_emplacement"] == "R01B2"
        assert mock_repo.create_emplacement.call_count == 6

    def test_rack_not_found(self):
        mock_repo = MagicMock()
        mock_repo.get_rack.return_value = None

        with pytest.raises(Exception, match="introuvable"):
            generate_emplacements_for_rack(num_rack="XXX", repo=mock_repo)

    def test_rack_without_id_raises_exception(self):
        mock_repo = MagicMock()
        mock_repo.get_rack.return_value = {
            "num_rack": "R01", "nb_rangee": 2, "nb_niveau": 3,
        }

        with pytest.raises(Exception, match="ID Odoo du rack"):
            generate_emplacements_for_rack(num_rack="R01", repo=mock_repo)
        mock_repo.create_emplacement.assert_not_called()

    def test_rack_with_zero_dimensions_raises_exception(self):
        mock_repo = MagicMock()
        mock_repo.get_rack.return_value = {
            "id": 5, "nb_rangee": 0, "nb_niveau": 3,
        }

        with pytest.raises(Exception, match="configuration invalide"):
            generate_emplacements_for_rack(num_rack="R01", repo=mock_repo)
        mock_repo.create_emplacement.assert_not_called()

    def test_generation_when_all_create_fail_raises_exception(self):
        mock_repo = MagicMock()
        mock_repo.get_rack.return_value = {
            "id": 5, "nb_rangee": 2, "nb_niveau": 2,
            "num_rack": "R01",
        }
        mock_repo.create_emplacement.return_value = None

        with pytest.raises(Exception, match="Aucun emplacement"):
            generate_emplacements_for_rack(num_rack="R01", repo=mock_repo)

    @patch("viseo_wh.service_layer.emplacement.emplacement_service._generate_qr_base64")
    def test_partial_creation_logs_errors_and_continues(self, mock_qr):
        mock_qr.return_value = "qr"
        mock_repo = MagicMock()
        mock_repo.get_rack.return_value = {
            "id": 5, "nb_rangee": 2, "nb_niveau": 2,
            "num_rack": "R01",
        }
        mock_repo.create_emplacement.side_effect = [
            {**BASE_EMP, "num_emplacement": "R01A0"},
            None,
            {**BASE_EMP, "num_emplacement": "R01B0"},
            None,
        ]

        results = generate_emplacements_for_rack(num_rack="R01", repo=mock_repo)

        assert len(results) == 2
        assert results[0]["num_emplacement"] == "R01A0"
        assert results[1]["num_emplacement"] == "R01B0"


class TestUpdateEmplacementProperties:
    def test_success(self):
        mock_repo = MagicMock()
        mock_repo.update_emplacement_properties.return_value = {"success": True}

        result = update_emplacement_properties(num_emplacement="R01A0", repo=mock_repo)

        assert result == {"success": True}

    def test_failure_returns_none(self):
        mock_repo = MagicMock()
        mock_repo.update_emplacement_properties.return_value = None

        with pytest.raises(Exception, match="mettre à jour"):
            update_emplacement_properties(num_emplacement="R01A0", repo=mock_repo)

    def test_error_in_result(self):
        mock_repo = MagicMock()
        mock_repo.update_emplacement_properties.return_value = {"error": "Capacité dépassée"}
        with pytest.raises(Exception, match="Capacité dépassée"):
            update_emplacement_properties(num_emplacement="R01A0", repo=mock_repo)


class TestGenerateEmplacementQRCodePDF:
    @patch("viseo_wh.service_layer.emplacement.emplacement_service._generate_qr_image")
    @patch("viseo_wh.service_layer.emplacement.emplacement_service._build_qrcode_pdf")
    def test_successful_generation(self, mock_build, mock_qr_img):
        mock_qr_img.return_value = b"fake_png_bytes"
        mock_build.return_value = b"%PDF-mock"

        mock_repo = MagicMock()
        mock_repo.get_rack.return_value = {
            "id": 5, "nb_rangee": 2, "nb_niveau": 3, "num_rack": "R01",
        }

        result = generate_emplacement_qrcode_pdf(
            nom_dept="DepotA", couloir="C01", rack="R01", repo=mock_repo,
        )

        assert result == b"%PDF-mock"
        mock_repo.get_rack.assert_called_once_with(num_rack="R01")
        assert mock_qr_img.call_count == 6
        mock_build.assert_called_once()

        labels = mock_build.call_args[0][0]
        assert len(labels) == 6
        assert labels[0]["emplacement"] == "R01A0"
        assert labels[0]["dept"] == "DepotA"
        assert labels[0]["couloir"] == "C01"
        assert labels[0]["rangee"] == "A"
        assert labels[0]["niveau"] == 0
        assert labels[5]["emplacement"] == "R01B2"

    def test_rack_not_found_raises_exception(self):
        mock_repo = MagicMock()
        mock_repo.get_rack.return_value = None

        with pytest.raises(Exception, match="introuvable"):
            generate_emplacement_qrcode_pdf(
                nom_dept="D1", couloir="C1", rack="XXX", repo=mock_repo,
            )

    def test_invalid_rack_config_raises_exception(self):
        mock_repo = MagicMock()
        mock_repo.get_rack.return_value = {
            "id": 5, "nb_rangee": 0, "nb_niveau": 3, "num_rack": "R01",
        }

        with pytest.raises(Exception, match="configuration invalide"):
            generate_emplacement_qrcode_pdf(
                nom_dept="D1", couloir="C1", rack="R01", repo=mock_repo,
            )

    @patch("viseo_wh.service_layer.emplacement.emplacement_service._generate_qr_image")
    def test_qr_data_format(self, mock_qr_img):
        mock_qr_img.return_value = b"png"
        mock_repo = MagicMock()
        mock_repo.get_rack.return_value = {
            "id": 1, "nb_rangee": 1, "nb_niveau": 1, "num_rack": "Z01",
        }

        with patch(
            "viseo_wh.service_layer.emplacement.emplacement_service._build_qrcode_pdf",
            return_value=b"%PDF",
        ) as mock_build:
            generate_emplacement_qrcode_pdf(
                nom_dept="DeptX", couloir="Aisle2", rack="Z01", repo=mock_repo,
            )
            mock_qr_img.assert_called_once_with("Z01A0")
