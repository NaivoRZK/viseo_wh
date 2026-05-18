import pytest
from viseo_wh.domain import RackDTO


class TestRackDTO:
    def test_create_rack_dto(self):
        rack = RackDTO(
            num_rack="R01",
            num_couloir=5,
            num_rack_dans_couloir=1,
            nb_rangee=3,
            nb_niveau=4,
            charge_max=500.0,
            hauteur_case=0.5,
            largeur_case=0.4,
            profondeur_case=0.3,
            nb_cases=12,
            volume_case=0.06,
            charge_max_case=41.67,
        )
        assert rack.num_rack == "R01"
        assert rack.num_couloir == 5
        assert rack.num_rack_dans_couloir == 1
        assert rack.nb_rangee == 3
        assert rack.nb_niveau == 4
        assert rack.charge_max == 500.0
        assert rack.nb_cases == 12
        assert rack.volume_case == 0.06
        assert rack.charge_max_case == 41.67

    def test_rack_dto_without_couloir(self):
        rack = RackDTO(
            num_rack="R02",
            num_couloir=None,
            num_rack_dans_couloir=1,
            nb_rangee=1,
            nb_niveau=1,
            charge_max=0.0,
            hauteur_case=0.0,
            largeur_case=0.0,
            profondeur_case=0.0,
            nb_cases=1,
            volume_case=0.0,
            charge_max_case=0.0,
        )
        assert rack.num_couloir is None

    def test_rack_dto_is_immutable(self):
        rack = RackDTO(
            num_rack="R01", num_couloir=None, num_rack_dans_couloir=1,
            nb_rangee=1, nb_niveau=1, charge_max=0.0,
            hauteur_case=0.0, largeur_case=0.0, profondeur_case=0.0,
            nb_cases=1, volume_case=0.0, charge_max_case=0.0,
        )
        with pytest.raises(AttributeError):
            rack.num_rack = "R02"
