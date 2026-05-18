import pytest
from viseo_wh.domain import DepotDTO


class TestDepotDTO:
    def test_create_depot_dto(self):
        depot = DepotDTO(
            id=10,
            num_depot=1,
            nom_depot="Entrepôt A",
            contenu_depot="Pièces détachées",
            usr="jdoe",
        )
        assert depot.id == 10
        assert depot.num_depot == 1
        assert depot.nom_depot == "Entrepôt A"
        assert depot.contenu_depot == "Pièces détachées"
        assert depot.usr == "jdoe"

    def test_depot_dto_is_immutable(self):
        depot = DepotDTO(
            id=1,
            num_depot=1,
            nom_depot="Test",
            contenu_depot="",
            usr="admin",
        )
        with pytest.raises(AttributeError):
            depot.num_depot = 2

    def test_depot_dto_with_empty_strings(self):
        depot = DepotDTO(
            id=0,
            num_depot=0,
            nom_depot="",
            contenu_depot="",
            usr="",
        )
        assert depot.id == 0
        assert depot.num_depot == 0
        assert depot.nom_depot == ""
        assert depot.contenu_depot == ""
        assert depot.usr == ""
