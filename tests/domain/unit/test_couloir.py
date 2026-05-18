import pytest
from viseo_wh.domain import CouloirDTO


class TestCouloirDTO:
    def test_create_couloir_dto(self):
        couloir = CouloirDTO(
            num_couloir="C01",
            nom_couloir="A",
            id_depot=5,
            num_depot="100",
        )
        assert couloir.num_couloir == "C01"
        assert couloir.nom_couloir == "A"
        assert couloir.id_depot == 5
        assert couloir.num_depot == "100"

    def test_couloir_dto_without_depot(self):
        couloir = CouloirDTO(
            num_couloir="C02",
            nom_couloir="B",
            id_depot=None,
            num_depot="",
        )
        assert couloir.id_depot is None
        assert couloir.num_depot == ""

    def test_couloir_dto_is_immutable(self):
        couloir = CouloirDTO(
            num_couloir="C01", nom_couloir="A", id_depot=None, num_depot="",
        )
        with pytest.raises(AttributeError):
            couloir.num_couloir = "C02"
