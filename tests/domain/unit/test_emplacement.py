import pytest
from viseo_wh.domain import EmplacementDTO


class TestEmplacementDTO:
    def test_create_emplacement_dto(self):
        e = EmplacementDTO(
            num_emplacement="R01A0",
            num_rack_id=5,
            num_niveau=0,
            num_rangee="A",
            quantite=10,
            qrcode=None,
            volume_occupe=0.5,
            volume_libre=1.5,
            charge_occupee=10.0,
            charge_libre=90.0,
        )
        assert e.num_emplacement == "R01A0"
        assert e.num_rack_id == 5
        assert e.num_niveau == 0
        assert e.num_rangee == "A"
        assert e.quantite == 10
        assert e.qrcode is None
        assert e.volume_libre == 1.5
        assert e.charge_libre == 90.0

    def test_emplacement_dto_without_rack(self):
        e = EmplacementDTO(
            num_emplacement="R01B1",
            num_rack_id=None,
            num_niveau=1,
            num_rangee="B",
            quantite=0,
            qrcode=None,
            volume_occupe=0.0,
            volume_libre=0.0,
            charge_occupee=0.0,
            charge_libre=0.0,
        )
        assert e.num_rack_id is None

    def test_emplacement_dto_is_immutable(self):
        e = EmplacementDTO(
            num_emplacement="R01A0", num_rack_id=None, num_niveau=0,
            num_rangee="A", quantite=0, qrcode=None,
            volume_occupe=0.0, volume_libre=0.0,
            charge_occupee=0.0, charge_libre=0.0,
        )
        with pytest.raises(AttributeError):
            e.num_emplacement = "XXX"
